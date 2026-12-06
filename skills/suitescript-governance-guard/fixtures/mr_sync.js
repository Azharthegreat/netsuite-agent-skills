/**
 * @NApiVersion 2.1
 * @NScriptType MapReduceScript
 *
 * Sample for the governance guard: a small Map/Reduce that clears a sync
 * flag on customers. Each stage has its own limit per invocation.
 */
define(['N/record', 'N/search', 'N/email', 'N/runtime', 'N/log'], function (record, search, email, runtime, log) {

    function getInputData() {
        return search.create({
            type: search.Type.CUSTOMER,
            filters: [['custentity_needs_sync', 'is', 'T']],
            columns: ['subsidiary']
        });
    }

    function map(context) {
        var result = JSON.parse(context.value);

        var customer = record.load({ type: record.Type.CUSTOMER, id: result.id });
        customer.setValue({ fieldId: 'custentity_needs_sync', value: false });
        customer.setValue({ fieldId: 'custentity_last_sync', value: new Date() });
        customer.save();

        context.write({ key: result.values.subsidiary.value, value: result.id });
    }

    function reduce(context) {
        var syncLog = record.create({ type: 'customrecord_sync_log' });
        syncLog.setValue({ fieldId: 'custrecord_sync_subsidiary', value: context.key });
        syncLog.setValue({ fieldId: 'custrecord_sync_count', value: context.values.length });
        syncLog.save();
    }

    function summarize(summary) {
        var failures = 0;
        summary.mapSummary.errors.iterator().each(function (key, error) {
            failures += 1;
            log.error({ title: 'map failed for customer ' + key, details: error });
            return true;
        });

        var script = runtime.getCurrentScript();
        email.send({
            author: script.getParameter({ name: 'custscript_sync_author' }),
            recipients: script.getParameter({ name: 'custscript_sync_recipient' }),
            subject: 'Customer sync finished',
            body: 'Failures: ' + failures
        });
    }

    return {
        getInputData: getInputData,
        map: map,
        reduce: reduce,
        summarize: summarize
    };
});
