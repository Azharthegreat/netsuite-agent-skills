# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4412042824.html : N/render Module (member list, TemplateRenderer methods, 'print URL manipulation not supported')
- section_452452331542.html : render.transaction(options) (options, 10 units, 10 MB, advanced templates)
- section_455028930663.html : render.create() (Advanced PDF/HTML Templates feature required)
- section_4528574899.html : TemplateRenderer.setTemplateByScriptId(options)
- section_455108276366.html : TemplateRenderer.setTemplateById(options)
- section_456543212890.html : TemplateRenderer.addRecord(options)
- section_452241760253.html : TemplateRenderer.renderAsPdf()
- section_4528552999.html : TemplateRenderer.renderPdfToResponse(options)
- section_459426513671.html : TemplateRenderer.renderToResponse(options)
- section_459185424803.html : render.xmlToPdf(options) (xmlString, 10 units, 10 MB)
- section_4412215015.html : render.PrintMode (DEFAULT, HTML, PDF)
- section_4508822143.html : Using Custom Data Sources for Advanced Printing (formats, has_content guard, restrictions)
- section_1546876737.html : Using SuiteScript 2.x to Combine Multiple Data Sources in One Advanced Template
- section_4259402776.html : Using SuiteScript to Apply Advanced Templates to Non-Transaction Records
- section_4453706706.html : Using SuiteScript for Transaction Records (script id versus internal id, pdfset, 1,000 rows)
- section_157072844224.html : SuiteScript 2.1 API Governance (render, file, email rows; render.bom, render.packingSlip and render.pickingTicket are 10 units each)
- section_4247974825.html : file.File object (unsaved file can be attached to an email)
- section_4229271179.html : File.save() (20 units)
- section_4267284169.html : record.attach(options) (10 units)
- section_159984373188.html : FAQs for Advanced Printing (100 MB XML input limit)
- section_4314609319.html : http.ServerResponse (found through links, writeFile summary only)

## Not verified

- Option names for `addSearchResults` and `addQuery`. Not read in full. Check Oracle's pages before use.
- The community-reported errors `UNSUPPORTED_DATA_FORMAT` and `MISSING_PDF_PARAMETERS`, and the claim that a script id must be upper case. None is on an Oracle page read here.
- Whether `render.transaction` honours the form's advanced template when `formId` is omitted. Oracle says the template is associated through the custom form. Test with and without `formId`.
- `ServerResponse.writeFile` option details beyond `file` and `isInline` (from a search summary).
- Whether `inCustLocale` changes anything for a customer with no language set.
- The name of the PDF returned by `render.transaction` or `renderAsPdf`. The pages do not state a default. Set `pdf.name` before saving.
- Oracle's governance row for `email.send` is printed once after `email.send.promise`. Both are treated as 20.
