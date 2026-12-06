/**
 * @NApiVersion 2.1
 * @NScriptType Suitelet
 *
 * Returns a PDF in the browser. Two modes:
 *   ?mode=transaction&id=123            prints a transaction with its form template
 *   ?mode=template&type=invoice&id=123  renders the template from the script parameter
 *   add &debug=T to the template mode to see the XML after FreeMarker instead of the PDF
 *
 * Script parameter to create on the script record:
 *   custscript_example_pdf_template   Type: Free-Form Text   the template script id, for example CUSTTMPL_EXAMPLE_INVOICE
 *
 * Place it in a sandbox first. Put the Suitelet behind a role that may view the records it prints.
 * The record type is checked against a short list so the URL cannot load arbitrary record types.
 */
define(['N/runtime', 'N/record', 'N/log', './example_render_pdf_helper'], (runtime, record, log, pdfHelper) => {

    const ALLOWED_TYPES = {
        invoice: record.Type.INVOICE,
        salesorder: record.Type.SALES_ORDER,
        purchaseorder: record.Type.PURCHASE_ORDER
    };

    const onRequest = (context) => {
        const p = context.request.parameters;
        const id = Number(p.id);
        if (!id) {
            context.response.write('Missing or invalid id.');
            return;
        }
        try {
            if (p.mode === 'transaction') {
                const pdf = pdfHelper.renderTransactionPdf({ transactionId: id, formId: p.formid });
                context.response.writeFile({ file: pdf, isInline: true });
                return;
            }

            const type = ALLOWED_TYPES[String(p.type || '').toLowerCase()];
            if (!type) {
                context.response.write('Unsupported record type.');
                return;
            }
            const templateScriptId = runtime.getCurrentScript().getParameter({ name: 'custscript_example_pdf_template' });
            const options = {
                templateScriptId: templateScriptId,
                records: { record: record.load({ type: type, id: id }) }
            };

            if (p.debug === 'T') {
                context.response.setHeader({ name: 'Content-Type', value: 'text/plain' });
                context.response.write(pdfHelper.renderTemplateXml(options));
                return;
            }
            context.response.writeFile({ file: pdfHelper.renderTemplatePdf(options), isInline: true });
        } catch (e) {
            log.error({ title: e.name, details: e.message });
            context.response.write('The PDF could not be created. See the Execution Log.');
        }
    };

    return { onRequest };
});
