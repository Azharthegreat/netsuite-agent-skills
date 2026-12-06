/**
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 *
 * Custom module (no @NScriptType): helpers that add inventory assignment lines to the
 * Inventory Detail subrecord of a transaction item line, in standard mode.
 *
 * Pattern from Oracle's sublist subrecord example (purchase order, standard mode):
 *   rec.getSublistSubrecord({ sublistId: 'item', line, fieldId: 'inventorydetail' })
 *   subrec.insertLine / setSublistValue on 'inventoryassignment'
 *   no commitLine, and the subrecord is saved with the parent.
 *
 * Requirements: Advanced Bin / Numbered Inventory Management enabled, item is lot numbered or serialized.
 * receiptinventorynumber (inbound) is text. A serial number must not already exist for the item. Oracle's example
 * says to use a unique value. Reusing an existing lot number adds to that lot (verify in your account).
 * issueinventorynumber (outbound) is a select field: its value is the internal id of the existing
 * Inventory Number record (record type inventorynumber), not the lot or serial text. outbound() looks the
 * id up by item and number text before setting it.
 *
 * Writes to inventory. Run in sandbox first and ask before running in production.
 */
define(['N/error', 'N/search'], (error, search) => {

    const ASSIGNMENT = 'inventoryassignment';

    /**
     * Adds inbound assignments to one item line of a record already loaded or created in standard mode.
     * @param {N/record.Record} rec         Parent transaction, standard (non-dynamic) mode
     * @param {number} line                 Zero-based item line
     * @param {Array<{number: string, quantity: number}>} assignments  Unique lot or serial numbers
     * @param {number} lineQuantity         Quantity on the item line, used to check the total
     */
    const inbound = (rec, line, assignments, lineQuantity) => {
        const total = assignments.reduce((sum, a) => sum + Number(a.quantity), 0);
        if (total !== Number(lineQuantity)) {
            throw error.create({
                name: 'INVENTORY_DETAIL_QUANTITY_MISMATCH',
                message: 'Assignments total ' + total + ' but the line quantity is ' + lineQuantity + '.',
                notifyOff: true
            });
        }

        const subrec = rec.getSublistSubrecord({ sublistId: 'item', line, fieldId: 'inventorydetail' });

        assignments.forEach((a, i) => {
            subrec.insertLine({ sublistId: ASSIGNMENT, line: i });
            subrec.setSublistValue({ sublistId: ASSIGNMENT, fieldId: 'quantity', line: i, value: Number(a.quantity) });
            subrec.setSublistValue({ sublistId: ASSIGNMENT, fieldId: 'receiptinventorynumber', line: i, value: String(a.number) });
        });
    };

    /**
     * Returns the internal id of the Inventory Number record for one item and one lot or serial text.
     * @param {number|string} itemId
     * @param {string} numberText
     * @returns {number}
     */
    const findInventoryNumberId = (itemId, numberText) => {
        const hits = search.create({
            type: search.Type.INVENTORY_NUMBER,
            filters: [['item', 'anyof', itemId], 'AND', ['inventorynumber', 'is', String(numberText)]],
            columns: ['internalid']
        }).run().getRange({ start: 0, end: 2 });
        if (hits.length !== 1) {
            throw error.create({
                name: 'INVENTORY_NUMBER_NOT_FOUND',
                message: 'Expected one inventory number ' + numberText + ' for item ' + itemId + ', found ' + hits.length + '.',
                notifyOff: true
            });
        }
        return Number(hits[0].id);
    };

    /**
     * Adds outbound assignments (existing lot or serial numbers) to one item line, standard mode.
     * Each assignment gives either inventoryNumberId (internal id) or number (text, looked up by item).
     * @param {N/record.Record} rec         Parent transaction, standard (non-dynamic) mode
     * @param {number} line                 Zero-based item line
     * @param {Array<{number?: string, inventoryNumberId?: number, quantity: number}>} assignments
     * @param {number} lineQuantity         Quantity on the item line, used to check the total
     */
    const outbound = (rec, line, assignments, lineQuantity) => {
        const total = assignments.reduce((sum, a) => sum + Number(a.quantity), 0);
        if (total !== Number(lineQuantity)) {
            throw error.create({
                name: 'INVENTORY_DETAIL_QUANTITY_MISMATCH',
                message: 'Assignments total ' + total + ' but the line quantity is ' + lineQuantity + '.',
                notifyOff: true
            });
        }

        const itemId = rec.getSublistValue({ sublistId: 'item', fieldId: 'item', line });
        const subrec = rec.getSublistSubrecord({ sublistId: 'item', line, fieldId: 'inventorydetail' });
        if (subrec.getLineCount({ sublistId: ASSIGNMENT }) > 0) {
            throw error.create({
                name: 'INVENTORY_DETAIL_NOT_EMPTY',
                message: 'Line ' + line + ' already has inventory assignments. Review or remove them before adding new ones.',
                notifyOff: true
            });
        }

        assignments.forEach((a, i) => {
            const id = a.inventoryNumberId ? Number(a.inventoryNumberId) : findInventoryNumberId(itemId, a.number);
            subrec.insertLine({ sublistId: ASSIGNMENT, line: i });
            subrec.setSublistValue({ sublistId: ASSIGNMENT, fieldId: 'issueinventorynumber', line: i, value: id });
            subrec.setSublistValue({ sublistId: ASSIGNMENT, fieldId: 'quantity', line: i, value: Number(a.quantity) });
        });
    };

    return { inbound, outbound, findInventoryNumberId };
});
