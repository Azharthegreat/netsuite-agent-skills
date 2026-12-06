/**
 * @NApiVersion 2.1
 * @NScriptType MapReduceScript
 * @NModuleScope SameAccount
 *
 * Template: bulk job that stamps unprocessed invoices, grouped by customer.
 *
 * Replace: the SuiteQL text, the custom field id, and the write in reduce().
 * Script id for the script record: customscript_example_mr
 * Deployment id: customdeploy_example_mr
 *
 * Script parameters to create on the script record:
 *   custscript_example_mr_min_id   Integer Number   lowest transaction internal id to process (use to limit a test run)
 *   custscript_example_mr_author   List/Record -> Employee   sender for the error email (optional)
 *   custscript_example_mr_notify   Free-Form Text   recipient email address for the error email (optional)
 *
 * Deploy to a sandbox first. Do not deploy or run this in production without approval.
 */
define(['N/runtime', 'N/record', 'N/email', 'N/log'], (runtime, record, email, log) => {

    const PARAM = {
        MIN_ID: 'custscript_example_mr_min_id',
        AUTHOR: 'custscript_example_mr_author',
        NOTIFY: 'custscript_example_mr_notify'
    };

    // Keep this many units in hand in reduce(). Reduce allows 5,000 units per invocation.
    // submitFields on a transaction costs 10, so 100 is a ten-write safety margin.
    const UNITS_RESERVE = 100;
    const MAX_ERRORS_LOGGED = 100;
    const MAX_ERRORS_EMAILED = 20;

    /**
     * Stage 1. Returns a SuiteQL reference. Do not run the query here.
     * The input is "rows not yet processed", so a rerun after a failure picks up only what is left.
     */
    const getInputData = (inputContext) => {
        if (inputContext.isRestarted) {
            log.audit('getInputData restarted', 'Return value is saved only after the stage finishes.');
        }
        const minId = Number(runtime.getCurrentScript().getParameter({ name: PARAM.MIN_ID })) || 0;

        return {
            type: 'suiteql',
            query: `SELECT t.id, t.entity
                      FROM transaction t
                     WHERE t.type = 'CustInvc'
                       AND t.custbody_example_processed = 'F'
                       AND t.id >= ?
                     ORDER BY t.id`,
            params: [minId]
        };
    };

    /**
     * Stage 2. One row per call. Keep it light: parse, validate, emit.
     * Key = customer id, so reduce receives all of one customer's invoices together.
     * If you write to the record in map instead, key by that record's id.
     */
    const map = (mapContext) => {
        const row = JSON.parse(mapContext.value).values; // [id, entity], in select order
        const invoiceId = row[0];
        const customerId = row[1];
        if (invoiceId === null || invoiceId === undefined || customerId === null || customerId === undefined) {
            throw new Error('MISSING_COLUMN: row ' + mapContext.key + ' had no id or entity');
        }
        mapContext.write({ key: String(customerId), value: String(invoiceId) });
    };

    /**
     * Stage 3. One customer per call, with all of that customer's invoice ids in values.
     * Idempotent: writes absolute values and flips the flag in the same save.
     * Per-invoice failures are collected so the rest of the group still runs,
     * then thrown once at the end so the failure reaches reduceSummary.errors.
     */
    const reduce = (reduceContext) => {
        const customerId = reduceContext.key;
        const invoiceIds = reduceContext.values;
        const script = runtime.getCurrentScript();

        if (reduceContext.isRestarted) {
            log.audit('reduce restarted', 'customer ' + customerId + ', execution ' + reduceContext.executionNo);
        }

        let done = 0;
        let deferred = 0;
        const failures = [];

        for (let i = 0; i < invoiceIds.length; i++) {
            if (script.getRemainingUsage() < UNITS_RESERVE) {
                deferred = invoiceIds.length - i; // left unflagged, so the next run picks them up
                break;
            }
            try {
                record.submitFields({
                    type: record.Type.INVOICE,
                    id: invoiceIds[i],
                    values: {
                        custbody_example_processed: true,
                        memo: 'Processed by customscript_example_mr'
                    },
                    options: { enableSourcing: false, ignoreMandatoryFields: true }
                });
                done++;
            } catch (e) {
                failures.push({ invoiceId: invoiceIds[i], name: e.name, message: e.message });
            }
        }

        reduceContext.write({
            key: customerId,
            value: JSON.stringify({ done: done, deferred: deferred, failed: failures.length })
        });

        if (failures.length > 0) {
            throw new Error('REDUCE_PARTIAL_FAILURE customer ' + customerId + ': ' + JSON.stringify(failures));
        }
    };

    /**
     * Stage 4. Reports everything: input error, every map error, every reduce error, totals.
     */
    const summarize = (summaryContext) => {
        const problems = [];

        if (summaryContext.isRestarted) {
            log.audit('summarize restarted', 'Check what the previous summarize attempt already did.');
        }

        if (summaryContext.inputSummary.error) {
            problems.push({ stage: 'getInputData', key: '', text: describe(summaryContext.inputSummary.error) });
        }
        collect('map', summaryContext.mapSummary, problems);
        collect('reduce', summaryContext.reduceSummary, problems);

        let processed = 0;
        let deferredTotal = 0;
        let failedTotal = 0;
        summaryContext.output.iterator().each((key, value) => {
            const v = JSON.parse(value);
            processed += v.done;
            deferredTotal += v.deferred;
            failedTotal += v.failed;
            return true;
        });

        log.audit('Totals', JSON.stringify({
            processed: processed,
            deferredToNextRun: deferredTotal,
            failedInvoices: failedTotal,
            errorsReported: problems.length,
            usage: summaryContext.usage,
            concurrency: summaryContext.concurrency,
            yields: summaryContext.yields,
            seconds: summaryContext.seconds
        }));

        problems.slice(0, MAX_ERRORS_LOGGED).forEach((p) => {
            log.error(p.stage + ' error, key ' + p.key, p.text);
        });
        if (problems.length > MAX_ERRORS_LOGGED) {
            log.error('More errors not logged', (problems.length - MAX_ERRORS_LOGGED) + ' further errors');
        }

        if (problems.length > 0) {
            notify(problems);
        }
    };

    // ---- helpers -------------------------------------------------------

    /** Reads every error of one stage summary. The callback must return true to continue. */
    const collect = (stage, stageSummary, problems) => {
        stageSummary.errors.iterator().each((key, error) => {
            problems.push({ stage: stage, key: key, text: describe(error) });
            return true;
        });
    };

    /** Errors arrive as serialized strings. Parse when possible, keep the raw text otherwise. */
    const describe = (serialized) => {
        try {
            const e = JSON.parse(serialized);
            return (e.name || 'Error') + ': ' + (e.message || serialized);
        } catch (ignore) {
            return String(serialized);
        }
    };

    /**
     * Optional email. Author must be an Employee internal id, which is why the parameter
     * is a List/Record parameter pointing at Employee. email.send costs 20 units;
     * summarize allows 10,000.
     */
    const notify = (problems) => {
        const script = runtime.getCurrentScript();
        const author = Number(script.getParameter({ name: PARAM.AUTHOR }));
        const to = script.getParameter({ name: PARAM.NOTIFY });
        if (!author || !to) {
            return;
        }
        const lines = problems.slice(0, MAX_ERRORS_EMAILED).map((p) => p.stage + ' [' + p.key + '] ' + p.text);
        try {
            email.send({
                author: author,
                recipients: [to],
                subject: 'Map/Reduce ' + script.id + ' finished with ' + problems.length + ' error(s)',
                body: lines.join('\n') + (problems.length > MAX_ERRORS_EMAILED ? '\n...and more, see the Execution Log.' : '')
            });
        } catch (e) {
            log.error('Notification email failed', e.name + ': ' + e.message);
        }
    };

    return {
        config: {
            retryCount: 1,      // 0 to 3, map and reduce only. Safe here because the writes are idempotent.
            exitOnError: false  // true: leave the stage and go to summarize once retries are used up
        },
        getInputData,
        map,
        reduce,
        summarize
    };
});
