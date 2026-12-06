/**
 * Outbox enqueue user event. Never calls the external system.
 * It records "this record changed" in one open outbox row per record; a Map/Reduce script sends it.
 *
 * Placeholders to replace: record type, TRACKED field ids, outbox ids, script parameter id.
 * Deploy to the record type you sync. Test in a sandbox first.
 *
 * Script parameter:
 *   custscript_example_integration_user  (Integer)  internal id of the NetSuite user the external system logs in as.
 *                                         Changes made by that user are not queued (loop guard).
 *
 * @NApiVersion 2.1
 * @NScriptType UserEventScript
 * @NModuleScope SameAccount
 */
define(['N/record', 'N/search', 'N/runtime', 'N/log'], (record, search, runtime, log) => {
    const OUTBOX = 'customrecord_example_outbox';
    const F = {
        type: 'custrecord_example_ob_rectype',
        id: 'custrecord_example_ob_recid',
        event: 'custrecord_example_ob_event',
        status: 'custrecord_example_ob_status',
        fingerprint: 'custrecord_example_ob_fingerprint',
        attempts: 'custrecord_example_ob_attempts',
        nextMin: 'custrecord_example_ob_next_min',
        extKey: 'custrecord_example_ob_extkey'
    };
    // Fields whose change must reach the receiver. Placeholders: use your own field ids.
    const TRACKED = ['entity', 'total', 'memo', 'custbody_example_status'];

    const fingerprint = (rec) => JSON.stringify(TRACKED.map((id) => [id, rec.getValue({ fieldId: id })]));

    const nowMinutes = () => Math.floor(Date.now() / 60000);

    const isIntegrationUser = () => {
        const param = runtime.getCurrentScript().getParameter({ name: 'custscript_example_integration_user' });
        const integrationUserId = Number(param);
        return integrationUserId > 0 && Number(runtime.getCurrentUser().id) === integrationUserId;
    };

    const findOpenRow = (recType, recId) => {
        let rowId = null;
        search.create({
            type: OUTBOX,
            filters: [
                [F.type, 'is', recType], 'AND',
                [F.id, 'equalto', recId], 'AND',
                [[F.status, 'is', 'pending'], 'OR', [F.status, 'is', 'retry']]
            ],
            columns: ['internalid']
        }).run().each((result) => {
            rowId = result.id;
            return false;
        });
        return rowId;
    };

    const enqueue = (recType, recId, eventName, fp) => {
        const openRow = findOpenRow(recType, recId);
        if (openRow) {
            // Coalesce: keep one open row, refresh it, and make it due now. Attempts are kept on purpose.
            record.submitFields({
                type: OUTBOX,
                id: openRow,
                values: {
                    [F.event]: eventName,
                    [F.status]: 'pending',
                    [F.fingerprint]: fp,
                    [F.nextMin]: nowMinutes()
                }
            });
            return;
        }
        const row = record.create({ type: OUTBOX });
        row.setValue({ fieldId: F.type, value: recType });
        row.setValue({ fieldId: F.id, value: recId });
        row.setValue({ fieldId: F.event, value: eventName });
        row.setValue({ fieldId: F.status, value: 'pending' });
        row.setValue({ fieldId: F.fingerprint, value: fp });
        row.setValue({ fieldId: F.attempts, value: 0 });
        row.setValue({ fieldId: F.nextMin, value: nowMinutes() });
        // Stored now so a delete can still be sent after the source record is gone.
        row.setValue({ fieldId: F.extKey, value: recType + ':' + recId });
        row.save();
    };

    /**
     * @param {Object} context
     * @param {Record} context.newRecord
     * @param {Record} context.oldRecord
     * @param {string} context.type
     * @param {Object} context.UserEventType
     */
    const afterSubmit = (context) => {
        try {
            const UET = context.UserEventType;
            const isDelete = context.type === UET.DELETE;
            if (![UET.CREATE, UET.EDIT, UET.XEDIT, UET.DELETE].includes(context.type)) return;
            if (isIntegrationUser()) return; // loop guard: the external system's own writes are not echoed back

            const rec = isDelete ? context.oldRecord : context.newRecord;
            const fp = isDelete ? 'delete' : fingerprint(rec);

            // Skip an edit that changed none of the tracked fields. XEDIT carries only edited fields, so it always queues.
            if (context.type === UET.EDIT && context.oldRecord && fingerprint(context.oldRecord) === fp) return;

            enqueue(rec.type, rec.id, context.type, fp);
        } catch (e) {
            // The record is already saved. Log the id and error name only, never field values.
            // Keep a reconciliation job as the safety net for a lost enqueue.
            log.error({
                title: 'outbox enqueue failed',
                details: `record ${context.newRecord ? context.newRecord.id : 'unknown'}: ${e.name} ${e.message}`
            });
        }
    };

    return { afterSubmit };
});
