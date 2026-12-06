/**
 * Outbox processor. Sends due outbox rows to an external HTTPS endpoint, one call per row.
 *
 * Deploy as a scheduled Map/Reduce (every few minutes). Test in a sandbox against the receiver's test endpoint.
 *
 * Script parameters:
 *   custscript_example_api_url   (Free-form text) https URL of the receiver endpoint, no secrets in it
 * API Secret (Setup > Company > Preferences > API Secrets), restricted to this script and the receiver's host:
 *   custsecret_example_api_token
 *
 * @NApiVersion 2.1
 * @NScriptType MapReduceScript
 * @NModuleScope SameAccount
 */
define(['N/search', 'N/record', 'N/https', 'N/runtime', 'N/log'], (search, record, https, runtime, log) => {
    const OUTBOX = 'customrecord_example_outbox';
    const F = {
        type: 'custrecord_example_ob_rectype',
        id: 'custrecord_example_ob_recid',
        event: 'custrecord_example_ob_event',
        status: 'custrecord_example_ob_status',
        attempts: 'custrecord_example_ob_attempts',
        nextMin: 'custrecord_example_ob_next_min',
        key: 'custrecord_example_ob_key',
        extKey: 'custrecord_example_ob_extkey',
        lastErr: 'custrecord_example_ob_lasterr'
    };
    const TRACKED = ['entity', 'total', 'memo', 'custbody_example_status']; // same placeholders as the user event
    const MAX_ATTEMPTS = 6;
    const BASE_DELAY_MIN = 2;
    const CAP_DELAY_MIN = 120;
    const CONFIG_ERRORS = ['SSS_INVALID_HOST_CERT', 'SSS_INVALID_URL', 'SSS_MISSING_REQD_ARGUMENT']; // retrying cannot fix these

    const nowMinutes = () => Math.floor(Date.now() / 60000);

    const getInputData = () =>
        search.create({
            type: OUTBOX,
            filters: [
                [[F.status, 'is', 'pending'], 'OR', [F.status, 'is', 'retry']], 'AND',
                [F.nextMin, 'lessthanorequalto', nowMinutes()]
            ],
            columns: [
                search.createColumn({ name: 'internalid', sort: search.Sort.ASC }),
                F.type,
                F.id
            ]
        });

    // One reduce key per source record keeps that record's rows together and in order.
    const map = (context) => {
        const result = JSON.parse(context.value);
        const recType = result.values[F.type];
        const recId = result.values[F.id];
        context.write({ key: recType + ':' + recId, value: result.id });
    };

    const buildPayload = (recType, recId, extKey, eventName) => {
        if (eventName === 'delete') return { externalKey: extKey, deleted: true };
        try {
            const rec = record.load({ type: recType, id: recId });
            const modified = rec.getValue({ fieldId: 'lastmodifieddate' });
            const fields = {};
            TRACKED.forEach((id) => { fields[id] = rec.getValue({ fieldId: id }); });
            return {
                externalKey: extKey,
                version: modified instanceof Date ? modified.toISOString() : String(modified || ''),
                fields
            };
        } catch (e) {
            if (e.name === 'RCRD_DOES_NOT_EXIST') return { externalKey: extKey, deleted: true };
            throw e;
        }
    };

    const delayMinutes = (attempts, retryAfterSeconds) => {
        const exp = Math.min(CAP_DELAY_MIN, BASE_DELAY_MIN * Math.pow(2, attempts));
        const jittered = Math.round(exp * (1 + Math.random() * 0.2));
        const asked = retryAfterSeconds ? Math.ceil(retryAfterSeconds / 60) : 0;
        return Math.max(jittered, asked);
    };

    const finish = (rowId, status, attempts, extra) => {
        const values = Object.assign({ [F.status]: status, [F.attempts]: attempts }, extra || {});
        record.submitFields({ type: OUTBOX, id: rowId, values });
    };

    const sendRow = (rowId, apiUrl) => {
        const row = search.lookupFields({
            type: OUTBOX,
            id: rowId,
            columns: [F.type, F.id, F.event, F.status, F.attempts, F.extKey]
        });
        // Restart safety: a row already sent (or failed) in an earlier run or attempt is not sent again.
        if (row[F.status] !== 'pending' && row[F.status] !== 'retry') return 'skipped';

        const attempts = Number(row[F.attempts] || 0) + 1;
        const recType = row[F.type];
        const recId = Number(row[F.id]);
        const payload = buildPayload(recType, recId, row[F.extKey], row[F.event]);
        const key = payload.externalKey + ':' + (payload.version || (payload.deleted ? 'deleted' : rowId));

        let response;
        try {
            response = https.post({
                url: apiUrl,
                body: JSON.stringify(payload),
                headers: {
                    'Content-Type': 'application/json',
                    'Idempotency-Key': key, // header name is the receiver's choice, drop it if unsupported
                    Authorization: https.createSecureString({ input: 'Bearer {custsecret_example_api_token}' })
                }
            });
        } catch (e) {
            // Timeouts and network faults land here. Config faults will not fix themselves.
            const permanent = CONFIG_ERRORS.indexOf(e.name) !== -1;
            if (permanent || attempts >= MAX_ATTEMPTS) {
                finish(rowId, 'failed', attempts, { [F.key]: key, [F.lastErr]: String(e.name).slice(0, 300) });
                return 'failed';
            }
            finish(rowId, 'retry', attempts, {
                [F.key]: key,
                [F.nextMin]: nowMinutes() + delayMinutes(attempts),
                [F.lastErr]: String(e.name).slice(0, 300)
            });
            return 'retry';
        }

        const code = Number(response.code);
        log.audit({ title: 'outbox send', details: `row ${rowId} ${recType}:${recId} status ${code} attempt ${attempts}` });

        if (code >= 200 && code < 300) {
            finish(rowId, 'sent', attempts, { [F.key]: key, [F.lastErr]: '' });
            return 'sent';
        }
        const retryable = code === 408 || code === 429 || code >= 500;
        if (!retryable || attempts >= MAX_ATTEMPTS) {
            finish(rowId, 'failed', attempts, { [F.key]: key, [F.lastErr]: 'HTTP ' + code });
            return 'failed';
        }
        const retryAfter = Number(response.headers && response.headers['Retry-After']) || 0;
        finish(rowId, 'retry', attempts, {
            [F.key]: key,
            [F.nextMin]: nowMinutes() + delayMinutes(attempts, retryAfter),
            [F.lastErr]: 'HTTP ' + code
        });
        return 'retry';
    };

    const reduce = (context) => {
        const apiUrl = runtime.getCurrentScript().getParameter({ name: 'custscript_example_api_url' });
        const rowIds = context.values.map(Number).sort((a, b) => a - b); // lowest internal id first
        for (let i = 0; i < rowIds.length; i += 1) {
            const outcome = sendRow(rowIds[i], apiUrl);
            // Keep order for this record: stop at the first row that must be retried.
            if (outcome === 'retry') break;
        }
    };

    const summarize = (summary) => {
        if (summary.inputSummary.error) {
            log.error({ title: 'getInputData failed', details: summary.inputSummary.error });
        }
        summary.mapSummary.errors.iterator().each((key, error) => {
            log.error({ title: 'map error', details: `${key}: ${error}` });
            return true;
        });
        summary.reduceSummary.errors.iterator().each((key, error) => {
            log.error({ title: 'reduce error', details: `${key}: ${error}` });
            return true;
        });
        log.audit({ title: 'outbox run done', details: `usage ${summary.usage}, yields ${summary.yields}` });
    };

    // Rows are checked for status before sending, so a retried map or reduce does not resend a sent row.
    return { config: { retryCount: 2, exitOnError: false }, getInputData, map, reduce, summarize };
});
