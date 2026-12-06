/**
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 *
 * Custom module (no @NScriptType): sublist line helpers for a Record already loaded by the caller.
 * Load with define(['./example_sublist_helpers'], (lines) => { ... }).
 *
 * The caller loads and saves the record. Saving a transaction in production needs approval.
 * All ids are placeholders. Check field ids in the Records Browser for your record type.
 */
define(['N/log'], (log) => {

    /** Indexes of every line where fieldId equals value (string compare). Costs no units. */
    const findLines = (rec, sublistId, fieldId, value) => {
        const wanted = String(value);
        const found = [];
        const count = rec.getLineCount({ sublistId });
        for (let i = 0; i < count; i++) {
            const v = rec.getSublistValue({ sublistId, fieldId, line: i });
            if (String(v) === wanted) {
                found.push(i);
            }
        }
        return found;
    };

    /**
     * Removes the given line indexes from the highest to the lowest, so a removal never
     * shifts a line that is still waiting. Returns how many lines were removed.
     */
    const removeLinesDescending = (rec, sublistId, indexes, ignoreRecalc = false) => {
        const before = rec.getLineCount({ sublistId });
        const ordered = Array.from(new Set(indexes)).sort((a, b) => b - a);
        ordered.forEach((line) => {
            rec.removeLine({ sublistId, line, ignoreRecalc });
        });
        const after = rec.getLineCount({ sublistId });
        if (before - after !== ordered.length) {
            log.error({ title: 'removeLinesDescending', details: 'expected ' + ordered.length + ' removed, got ' + (before - after) });
        }
        return before - after;
    };

    /**
     * Splits lines into editable and skipped, using a state check you supply, for example
     * (rec, i) => Number(rec.getSublistValue({ sublistId: 'item', fieldId: 'quantityfulfilled', line: i })) > 0
     * Confirm the state field ids for your record type before use.
     */
    const partitionByState = (rec, sublistId, indexes, isLocked) => {
        const editable = [];
        const skipped = [];
        indexes.forEach((i) => (isLocked(rec, i) ? skipped : editable).push(i));
        return { editable, skipped };
    };

    /** Standard mode: set one field on many lines. Re-read indexes after any removal. */
    const setFieldOnLines = (rec, sublistId, fieldId, value, indexes) => {
        indexes.forEach((line) => {
            rec.setSublistValue({ sublistId, fieldId, line, value });
        });
    };

    /**
     * Standard mode: write inventory assignments on an item line's inventorydetail subrecord.
     * assignments: [{ quantity: 1, number: 'LOT-001' }]
     * issue = false uses receiptinventorynumber (adds stock, for example a purchase order). number is
     *   the lot or serial text, as in Oracle's example.
     * issue = true uses issueinventorynumber (picks existing numbers, for example a sales order). This is a
     *   select field, so number must be the internal id of the existing inventory number record, not the
     *   lot text (verify in your account; setSublistText with the text is the alternative to test).
     * The subrecord is saved when the parent record is saved. Do not save it separately.
     * Requires Advanced Bin / Numbered Inventory Management for lot and serial items.
     */
    const writeInventoryDetailStandard = (rec, line, assignments, issue = false) => {
        const subrec = rec.getSublistSubrecord({ sublistId: 'item', fieldId: 'inventorydetail', line });
        const numberField = issue ? 'issueinventorynumber' : 'receiptinventorynumber';

        assignments.forEach((a, i) => {
            subrec.insertLine({ sublistId: 'inventoryassignment', line: i });
            subrec.setSublistValue({ sublistId: 'inventoryassignment', fieldId: 'quantity', line: i, value: a.quantity });
            subrec.setSublistValue({ sublistId: 'inventoryassignment', fieldId: numberField, line: i, value: a.number });
        });
    };

    /**
     * Dynamic mode: same job, same rule for number. Commit the subrecord line, then the parent line.
     */
    const writeInventoryDetailDynamic = (rec, line, assignments, issue = false) => {
        const numberField = issue ? 'issueinventorynumber' : 'receiptinventorynumber';

        rec.selectLine({ sublistId: 'item', line });
        const subrec = rec.getCurrentSublistSubrecord({ sublistId: 'item', fieldId: 'inventorydetail' });

        assignments.forEach((a) => {
            subrec.selectNewLine({ sublistId: 'inventoryassignment' });
            subrec.setCurrentSublistValue({ sublistId: 'inventoryassignment', fieldId: 'quantity', value: a.quantity });
            subrec.setCurrentSublistValue({ sublistId: 'inventoryassignment', fieldId: numberField, value: a.number });
            subrec.commitLine({ sublistId: 'inventoryassignment' });
        });

        rec.commitLine({ sublistId: 'item' });
    };

    return { findLines, removeLinesDescending, partitionByState, setFieldOnLines, writeInventoryDetailStandard, writeInventoryDetailDynamic };
});
