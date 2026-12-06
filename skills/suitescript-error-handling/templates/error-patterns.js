/**
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 *
 * Custom module (no @NScriptType): error helpers for server scripts.
 * Load it with define(['./example_errors'], (errs) => { ... }). Adjust the path to where you store it.
 * error.create is for server scripts. Do not load this module from a client script.
 */
define(['N/error', 'N/log'], (error, log) => {

    /**
     * Throws a SuiteScriptError. notify = false (the default here) sets notifyOff true, which
     * suppresses the email to the users on the script record's Unhandled Errors subtab.
     * Use notify = true only when the owner should be emailed.
     */
    const fail = (name, message, notify) => {
        throw error.create({
            name: name,
            message: message,
            notifyOff: notify !== true
        });
    };

    /**
     * Turns anything that was thrown into a plain object safe to log.
     * Handles SuiteScriptError, native Error and thrown strings.
     */
    const describe = (e) => {
        if (e === null || e === undefined) {
            return { name: 'UNKNOWN', message: 'null or undefined was thrown' };
        }
        if (typeof e === 'string') {
            return { name: 'STRING_THROWN', message: e };
        }
        return {
            name: e.name || 'UNKNOWN',
            message: e.message || String(e),
            id: e.id || null,
            stack: Array.isArray(e.stack) ? e.stack.slice(0, 5) : String(e.stack || '').split('\n').slice(0, 5)
        };
    };

    /** Logs one failure with the context a person needs to find the record. */
    const logFailure = (title, e, context) => {
        log.error({
            title: String(title).slice(0, 99),   // title is limited to 99 characters
            details: JSON.stringify({ error: describe(e), context: context || {} })
        });
    };

    /**
     * Scheduled pattern: process each item, catch per item, count, then fail once at the end.
     * @param {Array} items
     * @param {Function} work   called with one item, may throw
     * @param {Function} idOf   returns an identifier to log for an item
     */
    const processAll = (items, work, idOf) => {
        const failures = [];
        items.forEach((item) => {
            try {
                work(item);
            } catch (e) {
                failures.push(idOf(item));
                logFailure('Item failed', e, { id: idOf(item) });
            }
        });
        if (failures.length) {
            fail('BATCH_HAD_FAILURES', failures.length + ' of ' + items.length + ' items failed. First ids: ' +
                failures.slice(0, 10).join(', '), true);
        }
    };

    /**
     * Map/Reduce summarize helper: collects every stage error into one list.
     * Oracle's sample reads each stored error with JSON.parse(value).message.
     * Call it from summarize(summary) and decide what to do with the list.
     */
    const collectMapReduceErrors = (summary) => {
        const found = [];
        if (summary.inputSummary && summary.inputSummary.error) {
            found.push({ stage: 'getInputData', key: null, message: String(summary.inputSummary.error) });
        }
        [['map', summary.mapSummary], ['reduce', summary.reduceSummary]].forEach((pair) => {
            const stage = pair[0];
            const stageSummary = pair[1];
            if (!stageSummary) { return; }
            stageSummary.errors.iterator().each((key, value) => {
                let message = value;
                try { message = JSON.parse(value).message; } catch (ignore) { /* value was not JSON */ }
                found.push({ stage: stage, key: key, message: message });
                return true; // keep iterating
            });
        });
        return found;
    };

    /**
     * RESTlet wrapper. Expected failures are thrown with fail(...) and come back as an error body.
     * A caught error returns HTTP 200, so callers must read the body. An uncaught runtime error returns 400.
     * Design the envelope with your callers, see restlet-api-designer.
     */
    const restletSafe = (handler) => (requestBody) => {
        try {
            return { ok: true, data: handler(requestBody) };
        } catch (e) {
            const d = describe(e);
            logFailure('RESTlet failed', e, {});
            return { ok: false, error: { code: d.name, message: d.message } };
        }
    };

    return { fail, describe, logFailure, processAll, collectMapReduceErrors, restletSafe };
});

/*
 * Usage sketches (not part of the module):
 *
 * User Event beforeSubmit, expected rule violation, no email to the owner:
 *   if (total > limit) { errs.fail('CREDIT_LIMIT_EXCEEDED', 'Order total exceeds the available credit.'); }
 *
 * Map/Reduce summarize, fail the job when any stage had errors so it does not look successful:
 *   const problems = errs.collectMapReduceErrors(summary);
 *   if (problems.length) {
 *       log.error('Job had errors', JSON.stringify(problems.slice(0, 20)));
 *       errs.fail('MR_HAD_ERRORS', problems.length + ' errors. See the Execution Log.', true);
 *   }
 *
 * RESTlet:
 *   return { post: errs.restletSafe((body) => createThing(body)) };
 */
