/**
 * Copies the customer's default memo onto a sales order.
 *
 * @NApiVersion 2.0
 * @NScriptType UserEventScript
 * @NModuleScope SameAccount
 */
define(['N/record', 'N/search', 'N/currentRecord'], (record, search) => {

    const beforeSave = (context) => {
        const order = record.load({
            type: record.Type.SALESORDER,
            id: context.newRecord.id
        });

        const customer = record.loadRecord({
            type: record.Type.CUSTOMER,
            id: order.getValue({ fieldId: 'entity' })
        });

        const hits = search.create({
            type: search.Type.CUSTOMER,
            filters: [['internalid', search.Operator.EQUALS, customer.id]],
            columns: ['custentity_default_memo']
        }).run().getRange({ start: 0, end: 1 });

        if (hits.length && order.getSublistLineCount({ sublistId: 'item' }) > 0) {
            order.setFieldValue('memo', hits[0].getValue('custentity_default_memo'));
            order.save();
        }

        currentRecord.get().setValue({ fieldId: 'memo', value: 'synced' });
    };

    return {
        beforeSave: beforeSave
    };
});
