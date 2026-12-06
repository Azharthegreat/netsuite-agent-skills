/**
 * @NApiVersion 2.1
 * @NScriptType WorkflowActionScript
 * @NModuleScope SameAccount
 *
 * Workflow Action template: checks that every item line on the current record has a quantity
 * of at least a minimum, and returns 1 (all lines pass) or 0 (a line fails).
 *
 * Script record setup:
 *   - Parameters subtab, Return Type: a numeric type (pick the matching option in your account).
 *   - Script parameter custscript_example_wa_minqty   Type: Decimal Number   Default: 1
 * Workflow setup:
 *   - A workflow field of the same type as the Return Type.
 *   - Add this custom action to a state and select that field in Store Result In.
 *
 * Do not call Record.save() on newRecord or oldRecord. The workflow saves the record.
 * All actions in one workflow state share 1,000 usage units.
 */
define(['N/runtime', 'N/log'], (runtime, log) => {

    const SUBLIST_ID = 'item';
    const FIELD_ID = 'quantity';

    /**
     * @param {Object} scriptContext
     * @param {Record} scriptContext.newRecord
     * @param {Record} scriptContext.oldRecord   may be missing on create, guard before use
     * @param {number} [scriptContext.workflowId]
     * @param {string} [scriptContext.type]
     * @returns {number} 1 when every line passes, 0 otherwise
     */
    const onAction = (scriptContext) => {
        const newRecord = scriptContext.newRecord;
        const minQty = readMinQuantity();

        log.debug('onAction start', JSON.stringify({
            workflowId: scriptContext.workflowId || null,
            eventType: scriptContext.type || null,
            hasOldRecord: Boolean(scriptContext.oldRecord)
        }));

        const lineCount = newRecord.getLineCount({ sublistId: SUBLIST_ID });
        // Lines are 0-based in SuiteScript 2.x.
        for (let line = 0; line < lineCount; line += 1) {
            const raw = newRecord.getSublistValue({ sublistId: SUBLIST_ID, fieldId: FIELD_ID, line: line });
            const quantity = Number(raw);
            if (Number.isNaN(quantity) || quantity < minQty) {
                log.audit('Line failed', JSON.stringify({ line: line, quantity: raw, minimum: minQty }));
                return 0;
            }
        }

        log.debug('onAction end', 'all ' + lineCount + ' lines passed');
        return 1;
    };

    /** Reads the minimum from a script parameter. Falls back to 1 when it is not set. */
    const readMinQuantity = () => {
        const raw = runtime.getCurrentScript().getParameter({ name: 'custscript_example_wa_minqty' });
        const value = Number(raw);
        return raw === null || raw === '' || Number.isNaN(value) ? 1 : value;
    };

    return { onAction };
});
