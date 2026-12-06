/**
 * Copies the customer's default memo onto a new sales order and logs usage.
 *
 * @NApiVersion 2.1
 * @NScriptType UserEventScript
 * @NModuleScope SameAccount
 */
define(['N/record', 'N/search', 'N/log', 'N/runtime'], (record, search, log, runtime) => {

    // The 1.0 version of this script called nlapiSubmitRecord. In 2.x there is
    // no record.submit() and no record.loadRecord(): these names are only here
    // to show that comments are ignored.
    const NOTE = 'record.loadRecord and search.Operator.EQUALS are not real names';

    const beforeSubmit = (context) => {
        if (context.type !== context.UserEventType.CREATE) {
            return;
        }
        const order = context.newRecord;
        const customerId = order.getValue({ fieldId: 'entity' });
        if (!customerId) {
            return;
        }
        const fields = search.lookupFields({
            type: search.Type.CUSTOMER,
            id: customerId,
            columns: ['custentity_default_memo']
        });
        if (fields.custentity_default_memo) {
            order.setValue({ fieldId: 'memo', value: fields.custentity_default_memo });
        }
    };

    const afterSubmit = (context) => {
        const customer = record.load({
            type: record.Type.CUSTOMER,
            id: context.newRecord.getValue({ fieldId: 'entity' }),
            isDynamic: true
        });
        customer.selectNewLine({ sublistId: 'contactroles' });
        customer.setCurrentSublistValue({ sublistId: 'contactroles', fieldId: 'email', value: 'buyer@example.com' });
        customer.commitLine({ sublistId: 'contactroles' });
        customer.save({ ignoreMandatoryFields: true });

        const recent = search.create({
            type: search.Type.SALES_ORDER,
            filters: [
                ['entity', search.Operator.ANYOF, customer.id], 'AND',
                ['mainline', search.Operator.IS, 'T']
            ],
            columns: [search.createColumn({ name: 'tranid', sort: search.Sort.DESC })]
        }).run().getRange({ start: 0, end: 5 });

        const script = runtime.getCurrentScript();
        log.audit({
            title: 'Order saved',
            details: `${recent.length} recent orders, ${script.getRemainingUsage()} units left. ${NOTE}`
        });
    };

    return { beforeSubmit, afterSubmit };
});
