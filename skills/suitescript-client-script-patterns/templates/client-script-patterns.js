/**
 * @NApiVersion 2.1
 * @NScriptType ClientScript
 * @NModuleScope SameAccount
 *
 * Template with the safe version of each common pattern. Field ids are placeholders:
 * custbody_example_qty, custbody_example_unit_price, custbody_example_total,
 * custbody_example_confirmed, custbody_example_line_count, custcol_example_note,
 * custbody_example_status.
 * Replace them, delete the patterns you do not need, and test in a sandbox form first.
 */
define(['N/https', 'N/ui/dialog', 'N/ui/message'], (https, dialog, message) => {

    // Re-entry guard for handlers that edit the record they listen to.
    let busy = false;

    const asNumber = (value) => Number(value) || 0;

    /**
     * pageInit runs when the form loads in edit mode.
     * fieldChanged does not run for values set through the page URL, so read those here.
     */
    const pageInit = (context) => {
        const rec = context.currentRecord;
        updateTotal(rec);
    };

    /**
     * Pattern 1: derived field without a loop.
     * ignoreFieldChange suppresses the change event for this write.
     */
    const updateTotal = (rec) => {
        const total = asNumber(rec.getValue({ fieldId: 'custbody_example_qty' })) *
            asNumber(rec.getValue({ fieldId: 'custbody_example_unit_price' }));
        if (asNumber(rec.getValue({ fieldId: 'custbody_example_total' })) !== total) {
            rec.setValue({ fieldId: 'custbody_example_total', value: total, ignoreFieldChange: true });
        }
    };

    const fieldChanged = (context) => {
        if (context.sublistId) {
            return;
        }
        const watched = ['custbody_example_qty', 'custbody_example_unit_price'];
        if (watched.indexOf(context.fieldId) !== -1) {
            updateTotal(context.currentRecord);
        }
        if (context.fieldId === 'custbody_example_status') {
            askForConfirmation(context.currentRecord);
        }
    };

    /**
     * Pattern 2: react after sourcing has finished.
     * postSourcing works on transaction forms only and fires only for fields that source others.
     */
    const postSourcing = (context) => {
        if (context.sublistId === 'item' && context.fieldId === 'item') {
            context.currentRecord.setCurrentSublistValue({
                sublistId: 'item',
                fieldId: 'custcol_example_note',
                value: 'Check lead time',
                ignoreFieldChange: true
            });
        }
    };

    /**
     * Pattern 3: add a line from script. forceSyncSourcing makes the sourced values
     * arrive before commitLine. Call this from a button handler, not from sublistChanged.
     */
    const addLine = (rec, itemId, quantity) => {
        busy = true;
        try {
            rec.selectNewLine({ sublistId: 'item' });
            rec.setCurrentSublistValue({ sublistId: 'item', fieldId: 'item', value: itemId, forceSyncSourcing: true });
            rec.setCurrentSublistValue({ sublistId: 'item', fieldId: 'quantity', value: quantity, forceSyncSourcing: true });
            rec.commitLine({ sublistId: 'item' });
        } finally {
            busy = false;
        }
    };

    /**
     * Pattern 4: sublistChanged with a guard. Prefer writing to body fields only.
     */
    const sublistChanged = (context) => {
        if (busy || context.sublistId !== 'item') {
            return;
        }
        busy = true;
        try {
            const rec = context.currentRecord;
            const lines = rec.getLineCount({ sublistId: 'item' });
            rec.setValue({ fieldId: 'custbody_example_line_count', value: lines, ignoreFieldChange: true });
        } finally {
            busy = false;
        }
    };

    /**
     * Pattern 5: validateField returns true to accept, false to reject.
     * Not available for list or box fields.
     */
    const validateField = (context) => {
        if (!context.sublistId && context.fieldId === 'custbody_example_qty') {
            const qty = asNumber(context.currentRecord.getValue({ fieldId: 'custbody_example_qty' }));
            if (qty < 0) {
                message.create({ type: message.Type.ERROR, title: 'Invalid quantity', message: 'Quantity cannot be negative.' }).show();
                return false;
            }
        }
        return true;
    };

    /**
     * Pattern 6: confirmation before save. The dialog is asynchronous, so ask during editing
     * and store the answer. saveRecord then decides synchronously.
     */
    const askForConfirmation = (rec) => {
        dialog.confirm({ title: 'Confirm status change', message: 'Mark this record as confirmed?' })
            .then((ok) => {
                rec.setValue({ fieldId: 'custbody_example_confirmed', value: ok === true, ignoreFieldChange: true });
            })
            .catch((e) => console.log('Dialog failed: ' + e.name + ' ' + e.message));
    };

    const saveRecord = (context) => {
        const rec = context.currentRecord;
        const statusSet = !!rec.getValue({ fieldId: 'custbody_example_status' });
        if (statusSet && rec.getValue({ fieldId: 'custbody_example_confirmed' }) !== true) {
            message.create({ type: message.Type.ERROR, title: 'Not confirmed', message: 'Confirm the status change before saving.' }).show();
            return false;
        }
        return true;
    };

    /**
     * Pattern 7: server lookup without blocking the form and without a secret in the browser.
     * The Suitelet holds credentials and talks to the outside service.
     * Oracle lists the response properties as server-only in its table although client calls return them,
     * so confirm response.body in your own account.
     */
    const lookupStatus = (rec, customerId) => {
        return https.requestSuitelet.promise({
            scriptId: 'customscript_example_lookup',
            deploymentId: 'customdeploy_example_lookup',
            urlParams: { customerId: String(customerId) }
        }).then((response) => {
            const data = JSON.parse(response.body);
            rec.setValue({ fieldId: 'custbody_example_status', value: data.status, ignoreFieldChange: true });
        }).catch((e) => {
            console.log('Lookup failed: ' + e.name + ' ' + e.message);
        });
    };

    return {
        pageInit,
        fieldChanged,
        postSourcing,
        sublistChanged,
        validateField,
        saveRecord
    };
    // addLine and lookupStatus are helpers. Call them from your own button handler
    // or from another entry point; they are not entry points themselves.
});
