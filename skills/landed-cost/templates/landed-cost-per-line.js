/**
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 *
 * Custom module (no @NScriptType): adds landed cost to the lines of an existing item receipt
 * with the per line Landed Cost subrecord.
 *
 * Based on the pattern in Oracle's Landed Cost subrecord page. That page says:
 *   - server scripts only, user events are not supported
 *   - the parent transaction needs landedcostperline checked
 *   - each item needs Track Landed Cost
 *   - the Landed Costs feature must be enabled
 * Field ids below (landedcostperline, landedcost, landedcostdata, costcategory, amount) come from that page.
 * Confirm them in the Records Browser for your account version.
 *
 * Writing to a receipt changes inventory value. Run in sandbox first and ask before running in production.
 * Category ids are placeholders. Use the internal ids of your own Cost Category records.
 */
define(['N/record', 'N/log'], (record, log) => {

    /**
     * @param {number} receiptId  Internal id of the item receipt, for example 123
     * @param {number} line       Zero-based line on the item sublist
     * @param {Array<{category: number, amount: number}>} costs  Each category id and amount
     * @returns {number} the saved item receipt id
     */
    const addLandedCostToLine = (receiptId, line, costs) => {
        const receipt = record.load({ type: record.Type.ITEM_RECEIPT, id: receiptId, isDynamic: true });

        receipt.setValue({ fieldId: 'landedcostperline', value: true });

        receipt.selectLine({ sublistId: 'item', line });

        const landedCost = receipt.getCurrentSublistSubrecord({
            sublistId: 'item',
            fieldId: 'landedcost'
        });

        costs.forEach((c) => {
            landedCost.selectNewLine({ sublistId: 'landedcostdata' });
            landedCost.setCurrentSublistValue({ sublistId: 'landedcostdata', fieldId: 'costcategory', value: c.category });
            landedCost.setCurrentSublistValue({ sublistId: 'landedcostdata', fieldId: 'amount', value: c.amount });
            landedCost.commitLine({ sublistId: 'landedcostdata' });
        });

        receipt.commitLine({ sublistId: 'item' });

        const id = receipt.save();
        log.audit('Landed cost added', 'Item receipt ' + id + ', line ' + line + ', ' + costs.length + ' category row(s)');
        return id;
    };

    return { addLandedCostToLine };
});
