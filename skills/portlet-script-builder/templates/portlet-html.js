/**
 * @NApiVersion 2.1
 * @NScriptType Portlet
 *
 * Inline HTML portlet with escaped data. Create the script record with
 * Portlet Type = Inline HTML, then deploy.
 *
 * Script parameter to create on the script record (optional):
 *   custscript_example_portlet_message   Type: Free-Form Text
 *
 * portlet.html is raw HTML. Escape every value that came from a record, a parameter or a user.
 * Keep the work small, this runs on every dashboard load.
 */
define(['N/runtime'], (runtime) => {

    const escapeHtml = (value) => String(value === null || value === undefined ? '' : value)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');

    const render = (params) => {
        const portlet = params.portlet;
        portlet.title = 'Team Notice';

        const message = runtime.getCurrentScript().getParameter({ name: 'custscript_example_portlet_message' }) || 'No notice set.';
        const user = runtime.getCurrentUser();

        portlet.html =
            '<td><span>' +
            '<b>' + escapeHtml(message) + '</b><br />' +
            'Signed in as ' + escapeHtml(user.name) +
            '</span></td>';
    };

    return { render };
});
