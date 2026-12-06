---
name: n-render-pdf-from-script
description: Writes and reviews SuiteScript 2.1 code that makes PDFs with N/render. Covers render.transaction, render.create with a template script id, internal id or inline content, addRecord, addSearchResults, addQuery, addCustomDataSource, renderAsPdf, renderAsString, xmlToPdf, returning the PDF from a Suitelet, saving it to the File Cabinet, attaching it to a record or emailing it, and governance. Use when a script must print an invoice or custom document as PDF, when a rendered PDF is blank or throws, or when the 10 MB limit is hit.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# N/render: PDFs From Script

Printing a transaction from the UI is one click. Doing it from a script has its own rules: which call to use for a standard transaction versus a custom template, what name the template uses for the record, which calls cost units, and the 10 MB file limit. This skill picks the call, wires the data, and leaves the PDF where it is needed.

## When to use
- A Suitelet, scheduled script, Map/Reduce or User Event must produce a PDF of a transaction, a non-transaction record, or a custom document.
- The rendered PDF is blank, wrong, or `render` throws.
- Several data sources (records, search results, outside JSON) go into one template.
- The PDF must be saved, attached to a record, or sent by email.

## Workflow
1. **Pick the call.**
   - A standard transaction with its form's template: `render.transaction({ entityId, printMode, formId, inCustLocale })`. `entityId` is the transaction internal id. If the Advanced PDF/HTML Templates feature is on and the form has an advanced template, that template formats the output. 10 units, 10 MB file limit.
   - Anything else (custom layout, employee, custom record, merged data): `render.create()`, a template, data, then `renderAsPdf()`.
   - Raw BFO XML you already have: `render.xmlToPdf({ xmlString })`. 10 units, 10 MB limit.
2. **Choose how the template is supplied.** `setTemplateByScriptId({ scriptId })` (the usual way, find the id in the Template Setup popup of the template editor), `setTemplateById({ id })` (internal id, for special cases), or `renderer.templateContent = '<?xml ...'` for inline source. The Advanced PDF/HTML Templates feature must be enabled for `render.create()`.
3. **Bind the data.** `addRecord({ templateName, record })`: `templateName` is the variable the template uses, so `'record'` for `${record.tranid}`. A mismatch gives empty fields. `addSearchResults`, `addQuery` for result sets. `addCustomDataSource({ format, alias, data })` for outside data, with `render.DataSource.OBJECT`, `JSON`, `XML_DOC` or `XML_STRING`. The template guards each alias with `<#if alias?has_content>`.
4. **Render.** `renderAsPdf()` returns a `file.File` (no units). `renderAsString()` returns the XML after FreeMarker, which is the best debugging view. `renderPdfToResponse({ response })` writes the PDF to a Suitelet response. `renderToResponse({ response })` writes HTML.
5. **Deliver it.**
   - Suitelet: `context.response.writeFile({ file: pdf, isInline: true })` or `renderPdfToResponse`.
   - File Cabinet: set `pdf.name` and `pdf.folder`, then `pdf.save()` (20 units).
   - Attach: save first, then `record.attach({ record: { type: 'file', id }, to: { type, id } })` (10 units).
   - Email: pass `[pdf]` as `attachments` to `email.send`. An unsaved file is allowed. Limits and the author rule are in `netsuite-email-from-script`.
6. **Count the units.** `render.transaction` 10, `xmlToPdf` 10, `render.create`, `addRecord`, `renderAsPdf`, `renderAsString` 0, `file.save` 20, `record.load` varies by type, `email.send` 20. A User Event has 1,000 units, a Suitelet 1,000. Many PDFs belong in a Map/Reduce.
7. **Guard the size.** Output over 10 MB fails. Large tables mean fewer images, fewer pages per file, or one file per document. For many search rows, batch in groups of 1,000 or fewer and wrap them in `<pdfset>`.
8. **Test.** Sandbox, a record with zero lines, a long one, and one with `&` in a name. When a PDF is wrong, call `renderAsString()` and read the XML before blaming BFO. Ask the user before emailing or saving in production.

Use `templates/render-pdf-helper.js` for the helpers and `templates/render-pdf-suitelet.js` for a Suitelet.

## Rules
- N/render is server-script only. `render.create()` needs the Advanced PDF/HTML Templates feature.
- `entityId` in `render.transaction` is a transaction id, not a customer id. `printMode` comes from `render.PrintMode` (`DEFAULT`, `HTML`, `PDF`) and defaults to the company or user preference.
- `addRecord` takes an object `{ templateName, record }`. Older code with two positional arguments appears in Oracle samples. Prefer the object form.
- `renderAsString()` followed by `render.xmlToPdf({ xmlString })` is a valid two-step route and is Oracle's pattern for non-transaction records.
- Templates cannot reach a record you did not add. Add each record, subsidiary or other source under its own name.
- JSON passed to `addCustomDataSource` is handled as XML: no property name starting with a digit, all values are strings, and the structure must be known by the template.
- Custom data sources do not show in the editor preview.
- Returning an array or a bare string for `OBJECT` or `JSON` can raise `UNSUPPORTED_DATA_FORMAT` (community report, verify). Pass an object for `OBJECT` and a JSON string for `JSON`.
- `renderToResponse` and `renderPdfToResponse` return `void`.
- Do not load a record in a loop just to print a field the search could return.
- "Direct manipulation of the print URL is not supported" (Oracle). Use the module.

## Output
1. The script or module, using the templates, naming the template script id and the `templateName`.
2. The delivery path (response, file, attachment, email) and the folder id source.
3. A units estimate and the script type that fits the volume.
4. Test cases and the `renderAsString()` check.
5. A line for anything not verified.

## Example
Request: "A Suitelet should print a purchase order with our custom template and save a copy on the record. It returns a blank PDF."

Answer shape: the template uses `${record.tranid}` but the script called `addRecord({ templateName: 'po', ... })`, so `record` was empty. Use `templateName: 'record'`, load the PO with `record.load`, call `setTemplateByScriptId({ scriptId: 'CUSTTMPL_EXAMPLE_PO' })`, `renderAsPdf()`, then `writeFile` to the response. For the copy, set `pdf.name` and `pdf.folder` from a parameter, `save()`, and `record.attach` it to the PO. That costs 20 plus 10 units, plus the record load. Check with `renderAsString()` first in sandbox.
