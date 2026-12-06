/**
 * @NApiVersion 2.1
 * @NScriptType MapReduceScript
 * @NModuleScope SameAccount
 *
 * Template: retry processor for the integration queue record.
 *
 * One queue row per map call. Each run: find rows that are due, make one delivery attempt, write the
 * outcome back (Done, Retry with a later next-retry time, or Dead). No reduce stage.
 *
 * Replace: the field ids if you renamed them, the STATUS ids, deliver() and classify().
 * Script id for the script record: customscript_example_iq_mr
 * Deployment id: customdeploy_example_iq_mr (one deployment only, repeating)
 *
 * Script parameters to create on the script record:
 *   custscript_example_iq_endpoint   Free-Form Text   URL of the receiving API (test URL in the sandbox)
 *   custscript_example_iq_base_min   Integer Number   first retry delay in minutes (default 5)
 *   custscript_example_iq_cap_min    Integer Number   longest retry delay in minutes (default 360)
 *
 * Deploy to a sandbox first. Do not deploy or run this in production without approval.
 * Secrets: do not hard-code an API key here. See the suitescript-api-secrets skill.
 */
define(['N/search', 'N/record', 'N/runtime', 'N/https', 'N/log'], (search, record, runtime, https, log) => {

    const REC = 'customrecord_example_int_queue';

    const F = {
        STATUS: 'custrecord_example_iq_status',
        ATTEMPTS: 'custrecord_example_iq_attempts',
        MAX: 'custrecord_example_iq_maxattempts',
        NEXT: 'custrecord_example_iq_nextretry',
        LAST: 'custrecord_example_iq_lastattempt',
        CODE: 'custrecord_example_iq_lastcode',
        ERROR: 'custrecord_example_iq_lasterror',
        PAYLOAD: 'custrecord_example_iq_payload',
        IDEM: 'custrecord_example_iq_idemkey'
    };

    // Internal ids of the values in customlist_example_iq_status. Confirm in your account after deploy.
    const STATUS = { PENDING: 1, RETRY: 2, DONE: 3, DEAD: 4 };

    const PARAM = {
        ENDPOINT: 'custscript_example_iq_endpoint',
        BASE_MIN: 'custscript_example_iq_base_min',
        CAP_MIN: 'custscript_example_iq_cap_min'
    };

    const DEFAULT_BASE_MIN = 5;
    const DEFAULT_CAP_MIN = 360;
    const AUTH_MAX_ATTEMPTS = 3;     // 401 and 403 go Dead after this many attempts
    const ERROR_TEXT_MAX = 1000;     // Text Area holds 4,000 bytes (Oracle); 1,000 characters fits even at 4 bytes each

    /**
     * Stage 1. Return the search itself, do not run it here.
     * Date filter is coarse (whole days) on purpose. map() does the exact time check.
     * Verify in your account how 'today' behaves against a Date/Time field.
     */
    const getInputData = () => {
        return search.create({
            type: REC,
            filters: [
                [F.STATUS, search.Operator.ANYOF, [STATUS.PENDING, STATUS.RETRY]],
                'AND',
                [
                    [F.NEXT, search.Operator.ISEMPTY, ''],
                    'OR',
                    [F.NEXT, search.Operator.ONORBEFORE, 'today']
                ]
            ],
            columns: [{ name: 'internalid', sort: search.Sort.ASC }]
        });
    };

    /**
     * Stage 2. One attempt for one row. Every delivery error is caught here and written to the row.
     * An error thrown out of map() would leave the row unchanged and retried without counting.
     */
    const map = (mapContext) => {
        const rowId = JSON.parse(mapContext.value).id;
        const script = runtime.getCurrentScript();

        const row = record.load({ type: REC, id: rowId });   // full payload: search columns can truncate long text
        const status = Number(row.getValue({ fieldId: F.STATUS }));
        const next = row.getValue({ fieldId: F.NEXT });
        const now = new Date();

        if (status !== STATUS.PENDING && status !== STATUS.RETRY) return;   // a human changed it since the search
        if (next && new Date(next).getTime() > now.getTime()) return;       // not due yet (coarse filter let it in)

        const attempts = (Number(row.getValue({ fieldId: F.ATTEMPTS })) || 0) + 1;
        const maxAttempts = Number(row.getValue({ fieldId: F.MAX })) || 8;
        const payload = String(row.getValue({ fieldId: F.PAYLOAD }) || '');
        const idemKey = String(row.getValue({ fieldId: F.IDEM }) || '');
        const endpoint = String(script.getParameter({ name: PARAM.ENDPOINT }) || '');
        const baseMin = Number(script.getParameter({ name: PARAM.BASE_MIN })) || DEFAULT_BASE_MIN;
        const capMin = Number(script.getParameter({ name: PARAM.CAP_MIN })) || DEFAULT_CAP_MIN;

        let outcome;
        try {
            if (!endpoint) throw new Error('NO_ENDPOINT: script parameter ' + PARAM.ENDPOINT + ' is empty');
            outcome = classify(deliver(payload, idemKey, endpoint));
        } catch (e) {
            // Thrown before or during the call: timeouts and connection errors are retryable,
            // anything we cannot tell apart is treated the same way and capped by max attempts.
            outcome = { kind: 'retry', code: 0, message: (e.name || 'Error') + ': ' + (e.message || String(e)) };
        }

        let finalStatus;
        let nextRetry = null;
        if (outcome.kind === 'done') {
            finalStatus = STATUS.DONE;
        } else if (outcome.kind === 'dead') {
            finalStatus = STATUS.DEAD;
        } else if (outcome.kind === 'auth' && attempts >= AUTH_MAX_ATTEMPTS) {
            finalStatus = STATUS.DEAD;
        } else if (attempts >= maxAttempts) {
            finalStatus = STATUS.DEAD;
        } else {
            finalStatus = STATUS.RETRY;
            let delayMs = backoffMinutes(attempts, baseMin, capMin) * 60 * 1000;
            if (outcome.retryAfterSec && outcome.retryAfterSec * 1000 > delayMs) delayMs = outcome.retryAfterSec * 1000;
            nextRetry = new Date(now.getTime() + delayMs);
        }

        record.submitFields({
            type: REC,
            id: rowId,
            values: {
                [F.STATUS]: finalStatus,
                [F.ATTEMPTS]: attempts,
                [F.LAST]: now,
                [F.NEXT]: nextRetry,
                [F.CODE]: outcome.code,
                [F.ERROR]: outcome.kind === 'done' ? '' : String(outcome.message || '').slice(0, ERROR_TEXT_MAX)
            },
            options: { enableSourcing: false, ignoreMandatoryFields: true }
        });

        mapContext.write({ key: finalStatus === STATUS.DEAD ? 'dead' : (finalStatus === STATUS.DONE ? 'done' : 'retry'), value: String(rowId) });
    };

    /**
     * One HTTPS call. Replace the headers and URL handling for your integration.
     * Send the same idempotency key on every attempt so the receiver can drop duplicates.
     */
    const deliver = (payload, idemKey, endpoint) => {
        const res = https.post({
            url: endpoint,
            body: payload,
            headers: {
                'Content-Type': 'application/json',
                'Idempotency-Key': idemKey
                // Authorization: take it from a secret, see suitescript-api-secrets
            }
        });
        return { code: Number(res.code), body: String(res.body || ''), headers: res.headers || {} };
    };

    /**
     * Turn a response into a queue decision. Edit the rules to match the receiver's documentation.
     * kind: done | retry | auth | dead
     */
    const classify = (res) => {
        const code = res.code;
        if (code >= 200 && code < 300) return { kind: 'done', code: code, message: '' };

        const text = 'HTTP ' + code + ': ' + res.body;
        if (code === 429) return { kind: 'retry', code: code, message: text, retryAfterSec: headerSeconds(res.headers, 'Retry-After') };
        if (code === 408 || code === 425 || code >= 500) return { kind: 'retry', code: code, message: text };
        // Auth failures: keep the status only. Their bodies can echo token or account details.
        if (code === 401 || code === 403) return { kind: 'auth', code: code, message: 'HTTP ' + code };
        // 400, 404, 409, 410, 422 and anything else: repeating the same request will not change the answer.
        // If the receiver uses 409 for "already processed", map it to done instead.
        return { kind: 'dead', code: code, message: text };
    };

    const headerSeconds = (headers, name) => {
        const key = Object.keys(headers).find((k) => k.toLowerCase() === name.toLowerCase());
        const n = key ? Number(headers[key]) : NaN;   // only the seconds form; a date form is ignored
        return isNaN(n) ? 0 : n;
    };

    /** min(cap, base * 2^(attempts - 1)) with plus or minus 20 percent jitter, in minutes. */
    const backoffMinutes = (attempts, baseMin, capMin) => {
        const raw = Math.min(capMin, baseMin * Math.pow(2, attempts - 1));
        return raw * (0.8 + Math.random() * 0.4);
    };

    /**
     * Stage 3. Log totals and anything that escaped map(). The Dead alert comes from the saved search,
     * not from here.
     */
    const summarize = (summaryContext) => {
        if (summaryContext.inputSummary.error) {
            log.error('getInputData failed', summaryContext.inputSummary.error);
        }

        const counts = { done: 0, retry: 0, dead: 0 };
        summaryContext.output.iterator().each((key) => {
            counts[key] = (counts[key] || 0) + 1;
            return true;
        });

        let escaped = 0;
        summaryContext.mapSummary.errors.iterator().each((key, error) => {
            escaped++;
            if (escaped <= 50) log.error('Unhandled error for queue row ' + key, error);
            return true;
        });

        log.audit('Queue run', JSON.stringify({
            done: counts.done,
            retry: counts.retry,
            dead: counts.dead,
            unhandledErrors: escaped,
            seconds: summaryContext.seconds,
            usage: summaryContext.usage,
            yields: summaryContext.yields
        }));
    };

    return { getInputData, map, summarize };
});
