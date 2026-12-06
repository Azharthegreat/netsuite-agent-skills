/**
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 *
 * Custom module (no @NScriptType): PDF helpers on top of N/render.
 * Load it from a Suitelet, scheduled, Map/Reduce or User Event script with
 *   define(['./example_render_pdf_helper'], (pdfHelper) => { ... })
 * Adjust the path to where you store the file.
 *
 * Units: render.transaction 10, render.xmlToPdf 10, File.save 20, record.attach 10, email.send 20.
 * render.create, addRecord, renderAsPdf and renderAsString cost 0. Output limit 10 MB.
 * Server scripts only. Saving files or sending email in production needs the user's approval.
 */
define(['N/render', 'N/record', 'N/email', 'N/error'], (render, record, email, error) => {

    const fail = (name, message) => {
        throw error.create({ name: name, message: message, notifyOff: true });
    };

    /**
     * Prints a standard transaction as PDF with its form's template.
     * @param {Object} o
     * @param {number} o.transactionId  transaction internal id
     * @param {number} [o.formId]       transaction form number
     * @param {boolean} [o.inCustLocale]
     * @returns {file.File}
     */
    const renderTransactionPdf = (o) => {
        const id = Number(o.transactionId);
        if (!id) {
            fail('MISSING_TRANSACTION_ID', 'transactionId must be a transaction internal id.');
        }
        const options = { entityId: id, printMode: render.PrintMode.PDF };
        if (o.formId) {
            options.formId = Number(o.formId);
        }
        if (o.inCustLocale) {
            options.inCustLocale = true;
        }
        return render.transaction(options);
    };

    /** Builds a TemplateRenderer from the options shared by the two functions below. */
    const buildRenderer = (o) => {
        const renderer = render.create();
        if (o.templateScriptId) {
            renderer.setTemplateByScriptId({ scriptId: o.templateScriptId });
        } else if (o.templateId) {
            renderer.setTemplateById({ id: Number(o.templateId) });
        } else if (o.templateContent) {
            renderer.templateContent = o.templateContent;
        } else {
            fail('MISSING_TEMPLATE', 'Pass templateScriptId, templateId or templateContent.');
        }
        // records: { record: <record.Record>, subsidiary: <record.Record> }
        // The key is the variable name the template uses, for example ${record.tranid}.
        Object.keys(o.records || {}).forEach((name) => {
            renderer.addRecord({ templateName: name, record: o.records[name] });
        });
        // dataSources: [{ format: 'OBJECT', alias: 'extra', data: { ... } }]
        (o.dataSources || []).forEach((ds) => {
            renderer.addCustomDataSource({ format: render.DataSource[ds.format], alias: ds.alias, data: ds.data });
        });
        return renderer;
    };

    /**
     * Renders a template with records and custom data to a PDF file object.
     * @returns {file.File}
     */
    const renderTemplatePdf = (o) => buildRenderer(o).renderAsPdf();

    /**
     * Returns the XML after FreeMarker, before BFO. Use it to see what the template produced.
     * @returns {string}
     */
    const renderTemplateXml = (o) => buildRenderer(o).renderAsString();

    /** Saves a PDF file object to the File Cabinet. Costs 20 units. Returns the file id. */
    const savePdf = (o) => {
        if (!o.folder) {
            fail('MISSING_FOLDER', 'A File Cabinet folder id is required.');
        }
        o.pdf.name = o.name;
        o.pdf.folder = Number(o.folder);
        return o.pdf.save();
    };

    /** Attaches a saved file to a record. Costs 10 units. */
    const attachFile = (o) => {
        record.attach({
            record: { type: 'file', id: o.fileId },
            to: { type: o.recordType, id: o.recordId }
        });
    };

    /**
     * Emails a PDF. The file need not be saved. Costs 20 units.
     * author must be an Employee internal id (see the netsuite-email-from-script skill for the rules and limits).
     */
    const emailPdf = (o) => {
        email.send({
            author: Number(o.author),
            recipients: o.recipients,
            subject: o.subject,
            body: o.body,
            attachments: [o.pdf],
            relatedRecords: o.relatedRecords
        });
    };

    return { renderTransactionPdf, renderTemplatePdf, renderTemplateXml, savePdf, attachFile, emailPdf };
});
