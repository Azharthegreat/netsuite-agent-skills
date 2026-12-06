# N/render notes

From Oracle's N/render pages (see sources.md).

## Module members

| Member | Returns | Units | Notes |
|---|---|---|---|
| `render.transaction(options)` | `file.File` | 10 | PDF or HTML for a transaction. 10 MB |
| `render.statement(options)` | `file.File` | 10 | Customer statement |
| `render.packingSlip(options)` | `file.File` | 10 | |
| `render.pickingTicket(options)` | `file.File` | 10 | |
| `render.bom(options)` | `file.File` | 10 | |
| `render.xmlToPdf(options)` | `file.File` | 10 | `xmlString` string or `xml.Document`. 10 MB |
| `render.create()` | `TemplateRenderer` | 0 | Needs the Advanced PDF/HTML Templates feature |
| `render.mergeEmail(options)` | `EmailMergeResult` | 0 | `subject` and `body` read-only |
| `render.DataSource` | enum | | `XML_DOC`, `XML_STRING`, `OBJECT`, `JSON` |
| `render.PrintMode` | enum | | `DEFAULT`, `HTML`, `PDF` |

## render.transaction options

| Option | Type | Required | Notes |
|---|---|---|---|
| `entityId` | number | yes | Transaction internal id |
| `printMode` | `render.PrintMode` | no | Default is the company or user print preference |
| `formId` | number | no | Transaction form number |
| `inCustLocale` | boolean | no | With advanced templates prints in the customer's locale. Ignored with basic printing |

## TemplateRenderer

| Member | Notes |
|---|---|
| `setTemplateByScriptId({ scriptId })` | Since 2016.1. Script id from the Template Setup popup |
| `setTemplateById({ id })` | Since 2016.1. Internal id from the template URL. Standard and advanced both work |
| `templateContent` | Inline template source string |
| `addRecord({ templateName, record })` | Binds a `record.Record` to a variable name |
| `addSearchResults(...)`, `addQuery(...)` | Bind result sets. Check Oracle's pages for the option names before use |
| `addCustomDataSource({ format, alias, data })` | Outside data. Guard with `?has_content` |
| `renderAsString()` | XML after FreeMarker |
| `renderAsPdf()` | `file.File`, no parameters |
| `renderToResponse({ response })` | HTML to a response, returns void |
| `renderPdfToResponse({ response })` | PDF to a response, returns void |

## Custom data source formats

| Format | `data` | Template alias example |
|---|---|---|
| `render.DataSource.XML_DOC` | an XML document object | `XML` |
| `render.DataSource.XML_STRING` | XML as a string | `XML_STR` |
| `render.DataSource.OBJECT` | a JavaScript object | `JSON` |
| `render.DataSource.JSON` | a JSON string | `JSON_STR` |

Aliases are your choice, they are only examples from Oracle's page. Processing order: the template loads, record data loads, custom data is added, the form prints.

## Pattern: non-transaction record (employee)

```javascript
const renderer = render.create();
renderer.templateContent = employeeCardXml;          // inline template
renderer.addRecord({ templateName: 'employee', record: employeeRecord });
const xml = renderer.renderAsString();               // FreeMarker output
const pdf = render.xmlToPdf({ xmlString: xml });     // BFO step
```

The template reads `${employee.entityId}` and so on. Oracle's own sample for this topic has a stray quote in the template, a missing `N/record` import, and a variable that shadows the `file` module, so do not copy it as is.

## Pattern: batch of search results

Batch to 1,000 rows or fewer per render, wrap in `<pdfset>` with one `<pdf>` per document, so each block is processed on its own. Oracle's topic still shows SuiteScript 1.0 calls for this step. In 2.1 the equivalents are `search.create` or `search.load` with `runPaged`, and `render.create()` with `addSearchResults`.

## Governance summary

| Call | Units |
|---|---|
| `render.transaction`, `render.statement`, `render.packingSlip`, `render.pickingTicket`, `render.bom`, `render.xmlToPdf` | 10 each |
| `render.create`, `addRecord`, `addSearchResults`, `addQuery`, `renderAsPdf`, `renderAsString`, `mergeEmail` | 0 |
| `File.save` | 20 |
| `file.load` | 10 |
| `record.attach` | 10 |
| `email.send` | 20 |

## Failure reading guide

| Symptom | Likely cause |
|---|---|
| Blank fields | `templateName` does not match the template variable, or the field id is wrong |
| Blank PDF or "MISSING_PDF_PARAMETERS" (community report) | template not set, or the template script id is wrong |
| `UNSUPPORTED_DATA_FORMAT` (community report) | wrong data type for the chosen `DataSource` format |
| Works in UI print, fails in script | form without an advanced template, or `formId` not passed |
| Fails on size | output over 10 MB, or XML input over 100 MB |
| Custom data prints nothing | alias guard missing or alias name differs |
