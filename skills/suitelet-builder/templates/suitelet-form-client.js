/**
 * @NApiVersion 2.1
 * @NScriptType ClientScript
 *
 * Client script for suitelet-form.js. Attached with form.clientScriptModulePath.
 * Any function named in form.addButton({ functionName }) must be exported below.
 * Do not call N/log here: logging from a form-attached client script is unreliable.
 */
define(['N/currentRecord', 'N/ui/dialog'], (currentRecord, dialog) => {

    const SUBLIST = 'custpage_example_lines';

    const pageInit = (context) => {
        // context.currentRecord is available here. Nothing to set up in this template.
    };

    /** Runs when the user presses the Save (submit) button. Return false to stop the post. */
    const saveRecord = (context) => {
        const rec = context.currentRecord;
        const name = rec.getValue({ fieldId: 'custpage_example_name' });
        if (!name || !String(name).trim()) {
            dialog.alert({ title: 'Name needed', message: 'Enter a name before saving.' });
            return false;
        }
        return true;
    };

    /** Called by the "Clear lines" button added in the Suitelet. */
    const clearLines = () => {
        const rec = currentRecord.get();
        let count = rec.getLineCount({ sublistId: SUBLIST });
        while (count > 0) {
            rec.removeLine({ sublistId: SUBLIST, line: count - 1, ignoreRecalc: true });
            count -= 1;
        }
    };

    return { pageInit, saveRecord, clearLines };
});
