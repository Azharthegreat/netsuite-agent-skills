/**
 * @NApiVersion 2.1
 * @NScriptType UserEventScript
 * @NModuleScope SameAccount
 *
 * Sample for the governance guard. Works on a 20 line order in sandbox,
 * runs out of units on a large order.
 */
define(['N/record', 'N/search', 'N/log'], (record, search, log) => {

    /**
     * Stamps the total weight on the sales order and updates one audit
     * record per line.
     */
    const afterSubmit = (context) => {
        if (context.type === context.UserEventType.DELETE) {
            return;
        }

        const order = record.load({
            type: record.Type.SALES_ORDER,
            id: context.newRecord.id
        });
        const customerId = order.getValue({ fieldId: 'entity' });
        const lineCount = order.getLineCount({ sublistId: 'item' });
        let totalWeight = 0;

        for (let i = 0; i < lineCount; i++) {
            const itemId = order.getSublistValue({ sublistId: 'item', fieldId: 'item', line: i });
            const quantity = order.getSublistValue({ sublistId: 'item', fieldId: 'quantity', line: i });
            const auditId = order.getSublistValue({ sublistId: 'item', fieldId: 'custcol_line_audit', line: i });

            // A full item load on every line, only to read one field.
            const item = record.load({ type: record.Type.INVENTORY_ITEM, id: itemId });
            const weight = Number(item.getValue({ fieldId: 'weight' })) || 0;

            // The customer is the same on every line, yet it is looked up each time.
            const customer = search.lookupFields({
                type: search.Type.CUSTOMER,
                id: customerId,
                columns: ['custentity_ship_priority']
            });

            if (auditId) {
                record.submitFields({
                    type: 'customrecord_line_audit',
                    id: auditId,
                    values: {
                        custrecord_audit_weight: weight * quantity,
                        custrecord_audit_priority: customer.custentity_ship_priority
                    }
                });
            }

            totalWeight += weight * quantity;
        }

        order.setValue({ fieldId: 'custbody_total_weight', value: totalWeight });
        order.save({ ignoreMandatoryFields: true });
        log.audit({ title: 'afterSubmit', details: 'lines processed: ' + lineCount });
    };

    return { afterSubmit };
});
