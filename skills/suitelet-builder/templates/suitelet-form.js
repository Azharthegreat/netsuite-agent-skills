/**
 * @NApiVersion 2.1
 * @NScriptType Suitelet
 * @NModuleScope SameAccount
 *
 * Form Suitelet: GET renders the form, POST validates, saves, then redirects back (post/redirect/get).
 * Put suitelet-form-client.js in the same File Cabinet folder, or change CLIENT_SCRIPT_PATH.
 *
 * Deploy as Testing first. Leave Available Without Login off unless you have read
 * references/external-suitelets.md and the user has said yes.
 */
define(['N/ui/serverWidget', 'N/https', 'N/runtime', 'N/log'], (serverWidget, https, runtime, log) => {

    const CLIENT_SCRIPT_PATH = './suitelet-form-client.js'; // relative to this file
    const F_NAME = 'custpage_example_name';
    const F_NOTE = 'custpage_example_note';
    const F_MSG = 'custpage_example_msg';
    const SUBLIST = 'custpage_example_lines';
    const SL_ITEM = 'custpage_example_line_item';
    const SL_QTY = 'custpage_example_line_qty';
    const MAX_LINES = 50;

    const escapeHtml = (s) => String(s == null ? '' : s)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;').replace(/'/g, '&#39;');

    /** Builds the form. values and errorText are optional, used when a POST fails validation. */
    const buildForm = (values, errorText, doneText) => {
        const form = serverWidget.createForm({ title: 'Example Form' });
        form.clientScriptModulePath = CLIENT_SCRIPT_PATH; // use this or clientScriptFileId, not both

        if (errorText || doneText) {
            const msg = form.addField({ id: F_MSG, type: serverWidget.FieldType.INLINEHTML, label: 'Message' });
            msg.defaultValue = '<div>' + escapeHtml(errorText || doneText) + '</div>';
        }

        const name = form.addField({ id: F_NAME, type: serverWidget.FieldType.TEXT, label: 'Name' });
        name.isMandatory = true;
        if (values && values.name) { name.defaultValue = values.name; }

        const note = form.addField({ id: F_NOTE, type: serverWidget.FieldType.TEXTAREA, label: 'Note' });
        if (values && values.note) { note.defaultValue = values.note; }

        const sub = form.addSublist({
            id: SUBLIST,
            type: serverWidget.SublistType.INLINEEDITOR,
            label: 'Lines'
        });
        sub.addField({ id: SL_ITEM, type: serverWidget.FieldType.TEXT, label: 'Item' });
        sub.addField({ id: SL_QTY, type: serverWidget.FieldType.INTEGER, label: 'Quantity' });

        form.addSubmitButton({ label: 'Save' });
        // functionName must be exported by the client script attached above.
        form.addButton({ id: 'custpage_example_clear', label: 'Clear lines', functionName: 'clearLines' });
        return form;
    };

    /** Reads sublist rows on POST. Lines are zero-based and the field option is "name". */
    const readLines = (request) => {
        const count = request.getLineCount({ group: SUBLIST });
        const lines = [];
        for (let i = 0; i < count; i++) {
            lines.push({
                item: request.getSublistValue({ group: SUBLIST, name: SL_ITEM, line: i }),
                qty: request.getSublistValue({ group: SUBLIST, name: SL_QTY, line: i })
            });
        }
        return lines;
    };

    /** Returns an error string, or '' when the input is acceptable. */
    const validate = (name, lines) => {
        if (!name || !String(name).trim()) { return 'Name is required.'; }
        if (lines.length === 0) { return 'Add at least one line.'; }
        if (lines.length > MAX_LINES) { return 'At most ' + MAX_LINES + ' lines per save.'; }
        for (let i = 0; i < lines.length; i++) {
            const q = Number(lines[i].qty);
            if (!lines[i].item || !Number.isInteger(q) || q <= 0) {
                return 'Line ' + (i + 1) + ' needs an item and a whole quantity above zero.';
            }
        }
        return '';
    };

    const onRequest = (context) => {
        const request = context.request;
        const response = context.response;

        if (request.method === 'GET') {
            const done = request.parameters.custparam_status === 'saved' ? 'Saved.' : '';
            response.writePage(buildForm(null, '', done));
            return;
        }

        if (request.method !== 'POST') {
            response.write('Method not allowed.');
            return;
        }

        const name = request.parameters[F_NAME];
        const note = request.parameters[F_NOTE];
        const lines = readLines(request);
        const problem = validate(name, lines);
        if (problem) {
            response.writePage(buildForm({ name: name, note: note }, problem, ''));
            return;
        }

        try {
            // Do the work here. Stay inside the Suitelet's 1,000 usage units.
            // Past a few dozen records, submit a Map/Reduce instead (see n-task-orchestration).
            log.audit('Example form saved', JSON.stringify({ lines: lines.length }));
        } catch (e) {
            log.error('Example form failed', e.name + ': ' + e.message);
            response.writePage(buildForm({ name: name, note: note }, 'The save failed. Nothing was changed.', ''));
            return;
        }

        const me = runtime.getCurrentScript();
        response.sendRedirect({
            type: https.RedirectType.SUITELET,
            identifier: me.id,           // script id of this Suitelet
            id: me.deploymentId,         // deployment id
            parameters: { custparam_status: 'saved' }
        });
    };

    return { onRequest };
});
