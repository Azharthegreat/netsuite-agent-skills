/*
 * Before and after for one small User Event script. Not deployable as one file: the 1.0 half is
 * shown in a comment so you can compare the structure. The 2.1 half below the comment is the
 * file to upload.
 *
 * 1.0 version (function names were set on the script record):
 *
 *   function beforeSubmit(type) {
 *       if (type !== 'create' && type !== 'edit') { return; }
 *       var rec = nlapiGetNewRecord();
 *       var lines = rec.getLineItemCount('item');          // lines start at 1
 *       for (var i = 1; i <= lines; i++) {
 *           var qty = parseFloat(rec.getLineItemValue('item', 'quantity', i));
 *           if (qty < 1) {
 *               throw nlapiCreateError('INVALID_QTY', 'Quantity must be at least 1 on line ' + i, true);
 *           }
 *       }
 *       var memo = nlapiLookupField('customer', rec.getFieldValue('entity'), 'comments');
 *       nlapiLogExecution('DEBUG', 'memo', memo);
 *   }
 */

/**
 * @NApiVersion 2.1
 * @NScriptType UserEventScript
 * @NModuleScope SameAccount
 */
define(['N/error', 'N/search', 'N/log'], (error, search, log) => {

    const beforeSubmit = (context) => {
        // context.type is compared with context.UserEventType, no string literals.
        if (context.type !== context.UserEventType.CREATE && context.type !== context.UserEventType.EDIT) {
            return;
        }

        const rec = context.newRecord;                         // was nlapiGetNewRecord()
        const lines = rec.getLineCount({ sublistId: 'item' }); // was getLineItemCount
        for (let line = 0; line < lines; line += 1) {          // lines start at 0 in 2.x
            const qty = Number(rec.getSublistValue({ sublistId: 'item', fieldId: 'quantity', line: line }));
            if (qty < 1) {
                throw error.create({
                    name: 'INVALID_QTY',
                    message: 'Quantity must be at least 1 on line ' + (line + 1), // show 1-based to people
                    notifyOff: true
                });
            }
        }

        // nlapiLookupField becomes search.lookupFields. A select field comes back as [{ value, text }].
        const customerId = rec.getValue({ fieldId: 'entity' });
        const found = search.lookupFields({ type: search.Type.CUSTOMER, id: customerId, columns: ['comments'] });
        log.debug({ title: 'memo', details: found.comments });
    };

    return { beforeSubmit };
});
