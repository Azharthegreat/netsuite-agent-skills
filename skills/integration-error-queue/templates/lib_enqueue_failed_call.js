/**
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 *
 * Template: helper that writes one row to the integration queue.
 * Call it from the script that made the failing call (User Event, Scheduled, Map/Reduce, RESTlet).
 *
 * Save as SuiteScripts/example_lib/enqueue_failed_call.js and load it with a path relative to
 * the calling script, or by absolute File Cabinet path in define().
 *
 *   define(['./example_lib/enqueue_failed_call'], (queue) => {
 *       queue.enqueue({
 *           integration: 'carrier_api',
 *           operation: 'create_shipment',
 *           source: 'itemfulfillment:123',
 *           idempotencyKey: 'if-123-v1',
 *           payload: JSON.stringify(body),
 *           firstError: 'HTTP 503',
 *           firstCode: 503
 *       });
 *   });
 *
 * Do not call this inside a loop of thousands of rows without checking remaining usage.
 * Deploy to a sandbox first.
 */
define(['N/record', 'N/runtime'], (record, runtime) => {

    const REC = 'customrecord_example_int_queue';
    const STATUS = { PENDING: 1, RETRY: 2, DONE: 3, DEAD: 4 };   // internal ids of the status list values: verify
    const FIRST_RETRY_MIN = 5;
    const ERROR_TEXT_MAX = 1000;   // Text Area holds 4,000 bytes; 1,000 characters fits at up to 4 bytes each

    /**
     * @param {Object} o
     * @param {string} o.integration
     * @param {string} o.operation
     * @param {string} [o.source]
     * @param {string} o.idempotencyKey   stable across retries
     * @param {string} o.payload          exact body, no secrets
     * @param {string} [o.firstError]     when the inline attempt already failed
     * @param {number} [o.firstCode]
     * @param {boolean} [o.alreadyTried]  true: write as Retry with attempts 1
     * @returns {number} internal id of the new queue row
     */
    const enqueue = (o) => {
        const tried = Boolean(o.alreadyTried || o.firstError);
        const row = record.create({ type: REC });
        row.setValue({ fieldId: 'custrecord_example_iq_integration', value: o.integration });
        row.setValue({ fieldId: 'custrecord_example_iq_operation', value: o.operation });
        row.setValue({ fieldId: 'custrecord_example_iq_source', value: o.source || '' });
        row.setValue({ fieldId: 'custrecord_example_iq_idemkey', value: o.idempotencyKey });
        row.setValue({ fieldId: 'custrecord_example_iq_payload', value: o.payload });
        row.setValue({ fieldId: 'custrecord_example_iq_status', value: tried ? STATUS.RETRY : STATUS.PENDING });
        row.setValue({ fieldId: 'custrecord_example_iq_attempts', value: tried ? 1 : 0 });
        if (tried) {
            row.setValue({ fieldId: 'custrecord_example_iq_lastattempt', value: new Date() });
            row.setValue({ fieldId: 'custrecord_example_iq_nextretry', value: new Date(Date.now() + FIRST_RETRY_MIN * 60 * 1000) });
            row.setValue({ fieldId: 'custrecord_example_iq_lastcode', value: Number(o.firstCode) || 0 });
            row.setValue({ fieldId: 'custrecord_example_iq_lasterror', value: String(o.firstError || '').slice(0, ERROR_TEXT_MAX) });
        }
        return row.save({ ignoreMandatoryFields: false });
    };

    /** Units left in the calling script. Check this before enqueueing in a loop. */
    const remainingUsage = () => runtime.getCurrentScript().getRemainingUsage();

    return { enqueue, remainingUsage };
});
