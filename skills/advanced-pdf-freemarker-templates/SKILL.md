---
name: advanced-pdf-freemarker-templates
description: Writes, fixes and reviews NetSuite Advanced PDF/HTML templates, the XML documents that mix FreeMarker and BFO markup. Covers ${record.field} syntax, looping over line items, #if conditions, number and date formatting with nsformat functions, tables, page breaks, headers and footers, fonts, images, hidden fields, previewing, and how to read template errors such as Invalid PDF layout. Use when a printed invoice, sales order, purchase order or statement template shows blank fields, breaks across pages, fails to save, or needs a new layout.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Advanced PDF/HTML Templates (FreeMarker and BFO)

An advanced template is an XML document. NetSuite runs FreeMarker over it, then hands the result to the BFO report generator, which draws the PDF. A missing closing tag, an `&` in a URL, a nested table or a field that is hidden on the form fails in ways the editor describes badly. This skill gives the syntax that works and a way to find which of the three stages broke.

## When to use
- A field prints blank, prints the internal id, or prints unformatted.
- Line items do not loop, a long table is cut off, or text overlaps the footer.
- Save or preview fails, or printing shows "Invalid PDF layout".
- A new template is needed for a transaction, a statement or a non-transaction record.
- A font, logo, barcode or QR code must print.

## Workflow
1. **Confirm the feature and the editor.** The Advanced PDF/HTML Templates feature is under Setup > Company > Enable Features > SuiteCloud > SuiteBuilder. Customise a standard template in the template editor and use Source Code mode for anything beyond simple fields.
2. **Start from the skeleton.** Line 1 is the XML declaration, line 2 the DOCTYPE, then `<pdf>` (not `<html>`), `<head>` and `<body>`. HTML5 declarations are not supported. See `templates/invoice-lines.xml`.
3. **Find the field ids.** Use the SuiteScript Records Browser, or turn on Show Internal IDs (Home > Set Preferences > General > Defaults). Field, sublist and record ids match SuiteScript, camel case or lower case. Custom fields keep their `custbody_`, `custcol_` ids.
4. **Write fields with FreeMarker.**
   - Body field: `${record.tranid}`. Label: `${record.tranid@label}`.
   - Lines: `<#list record.item as item> ... ${item.item} ${item.quantity} ${item_index} </#list>`. One line: `${record.item[1].item}`. Check the count first with `record.item?size`.
   - A sublist with the same id as a field needs `@list`, for example `customer.currency@list`.
   - Conditions: `<#if record.shipaddress?has_content> ... </#if>`. Wrap comparisons in parentheses: `<#if (a > b)>`.
   - Extra models: `companyInformation`, `preferences`, `user`, and `${record@title}`.
5. **Format numbers, dates and money.** Use `nsformat_*`: `nsformat_date`, `nsformat_datetime`, `nsformat_time`, `nsformat_currency`, `nsformat_rate`, `nsformat_number`, `nsformat_percent`, `nsformat_boolean`. Fields from the record already print in NetSuite's format. Arithmetic results (`record.x + 1`) come out unformatted, so wrap them in `nsformat_number`.
6. **Layout with BFO rules.** Use a table with `table-layout: fixed` and explicit `width` values, avoid nested tables, close every tag (`<br />`), quote every attribute. `&nbsp;` does not render, use `<br />` or widths. Escape `&` as `&amp;` in text and URLs. Wrap data in `?html` when it may contain `&` or `<`.
7. **Handle pages.** Header, footer and watermark are macros in `<macrolist>`, applied on `<body header="..." header-height="..." footer="..." footer-height="...">`. The height is required or the macro is ignored. Use `<pagenumber />` and `<totalpages />`. `<pbr />` forces a new page and can switch macros. Only certain elements split across pages: `table`, `ul`, `ol`, `p`, `pre`, `h1` to `h4`, `blockquote`. A table inside a `td` is cut off at the page bottom. See `references/bfo-quirks.md`.
8. **Fonts and images.** An unavailable font needs a TTF in the File Cabinet and a `<link type="font" subtype="opentype" ...>` in `<head>`. Images need a full URL, or a File Cabinet file with Available Without Login (or Company-Wide Usage with the `<@filecabinet>` directive). The company logo comes from Company Information.
9. **Preview in stages.** The editor Preview builds a PDF from sample data, so it does not prove real data works. If Preview fails, the error gives the line and column. To prove real data, print a real record in sandbox, or render it from a script (see `n-render-pdf-from-script`). To split the stages, run `renderAsString()` first: that shows the XML after FreeMarker and before BFO. If the XML is right and the PDF fails, the problem is BFO. If the XML is wrong, it is FreeMarker.
10. **Save, then test the edge cases.** A transaction with zero lines, 60 lines (page break), a long description, a customer name with `&`, a blank optional field, a foreign currency. Do not switch production forms to a new template without the user's approval. Sandbox first.

## Rules
- Templates need well-formed XML. Unclosed or crossed tags break pages, sometimes only in another view.
- Do not put content between `</head>` and `<body>` or after `</body>`.
- Subrecords are not supported, except the inventory detail value list.
- Hidden form fields: a field with Show cleared on the custom form arrives as a string, a visible one as a Boolean. Write a test that works for both: `<#if (x?is_boolean && x) || (x?is_string && x == "T")>`.
- Percent widths on `<body>` can raise a "no size specified" style error (verify). Use absolute sizes.
- No absolute positioning. Use Transaction Layouts if exact placement is mandatory.
- You cannot preview HTML output, only PDF. `<pagenumber />` and `<totalpages />` resolve at the last stage of rendering, so FreeMarker cannot use them in declarations or conditions.
- `Print Using HTML` in Home > Set Preferences > Transaction causes "Invalid PDF layout". Clear it, and set the email attachment format to PDF.
- Oracle states XML input over 100 MB fails to print.
- Library versions are stated differently on two Oracle pages (FreeMarker 2.3.26, BFO 1.1.70 on one, BFO 1.2.10 on another). Verify in your account before relying on a BFO feature.
- Template problems go to NetSuite Support, not to BFO.
- Custom data sources do not show in Preview. Guard them with `<#if alias?has_content>`.

## Output
1. The template source (or the exact change), with fields from the Records Browser.
2. The stage that failed (FreeMarker, XML, BFO) and the evidence.
3. The test cases to run in sandbox and what to check on the page.
4. A line for anything not verified.

## Example
Request: "Our invoice PDF cuts off the item description when it is long, and the customer name `A&B Ltd` breaks the preview."

Answer shape: the description sits in a table cell inside another table, which BFO cuts at the page bottom, and a field with `&` is not escaped. Flatten the layout to one table, print `${item.description?html}`, and for descriptions over about 2,000 characters split the text with `?split("<br />")` into one row per paragraph, as Oracle's page-break topic shows. Test a 60-line invoice and `A&B Ltd` in sandbox, then print once with `renderAsString()` to read the XML.
