/**
 * @NApiVersion 2.1
 * @NScriptType UserEventScript
 * @NModuleScope SameAccount
 *
 * Same logic as ue_so_lines.js after applying two fix patterns:
 * the customer lookup is hoisted out of the loop, and one item search
 * replaces the item load on every line.
 */
define(['N/record', 'N/search', 'N/log'], (record, search, log) => {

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

        // Pass 1: collect the item ids. No governed calls in this loop.
        const itemIds = [];
        for (let i = 0; i < lineCount; i++) {
            itemIds.push(order.getSublistValue({ sublistId: 'item', fieldId: 'item', line: i }));
        }

        // One lookup for the customer, outside the loop.
        const customer = search.lookupFields({
            type: search.Type.CUSTOMER,
            id: customerId,
            columns: ['custentity_ship_priority']
        });

        // One search for every item weight, read into a map keyed by item id.
        const weightByItem = {};
        if (itemIds.length > 0) {
            search.create({
                type: search.Type.ITEM,
                filters: [['internalid', 'anyof', itemIds]],
                columns: ['weight']
            }).run().each((result) => {
                weightByItem[result.id] = Number(result.getValue({ name: 'weight' })) || 0;
                return true;
            });
        }

        // Pass 2: the only governed call left on each line is the audit update.
        let totalWeight = 0;
        for (let i = 0; i < lineCount; i++) {
            const itemId = order.getSublistValue({ sublistId: 'item', fieldId: 'item', line: i });
            const quantity = order.getSublistValue({ sublistId: 'item', fieldId: 'quantity', line: i });
            const auditId = order.getSublistValue({ sublistId: 'item', fieldId: 'custcol_line_audit', line: i });
            const weight = weightByItem[itemId] || 0;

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
