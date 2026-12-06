# Template errors and debugging

## How a template becomes a PDF

Oracle's FAQ describes three steps when you preview, print, or switch from WYSIWYG to Source Code:

1. NetSuite parses FreeMarker.
2. The BFO libraries validate the XML.
3. The PDF is generated from the BFO XML.

Find the failing step first. A FreeMarker error names a directive or an expression. An XML error names a tag or a character. A BFO error usually appears when the XML is valid but a layout or size rule is broken.

## Isolating a stage with a script

Run the template through `render.create()`, read `renderAsString()` and log or save that XML. If the XML is what you expect, pass it to `render.xmlToPdf({ xmlString })`. This runs the BFO step alone. See `n-render-pdf-from-script`. Do it in sandbox.

## Common messages and causes

| Message or symptom | Cause | Fix |
|---|---|---|
| "Invalid PDF layout. Please contact your administrator" | `Print Using HTML` is checked in Home > Set Preferences > Transaction | Clear it, set Transaction Email Attachment Format to PDF, save |
| Error with a line and column on save or preview | XML or FreeMarker syntax error at that position | Go to the position. Check the tag before it |
| FreeMarker parse error on `<#if a > b>` | The `>` closes the directive | `<#if (a > b)>` |
| FreeMarker error on `<#/if>` | Slash in the wrong place | `</#if>` |
| "Found unexpected directive" (community report) | Malformed `#if` and `#else` nesting | Check each `<#if>` has `</#if>` and `<#else>` is inside |
| Page prints blank where a field should be | Wrong field id, the field is hidden on the form, or the value is empty | Check the Records Browser. For hidden fields compare as string and Boolean (see skill rules). Guard with `?has_content` |
| Field prints the display text, you need the id | Select field returns the display text | Append `.internalId` |
| Preview works, real print fails | Preview uses sample data | Print a real record in sandbox. Use a script render to read the XML |
| Text overlaps the footer or vanishes | Long content in an element that does not split, or a table inside a `td` | Flatten tables, use elements that split, split long text by paragraph |
| Image or font missing | File not available without login, wrong URL, `&` not escaped | Fix availability, use `&amp;` |
| Unformatted number from a calculation | Arithmetic result is not NetSuite-formatted | Wrap in `nsformat_number` |
| Fails on large input | XML input over 100 MB | Reduce data, use `<pdfset>` batches |
| Body with a percent width fails with a size error (community, verify) | Percent width not accepted on `<body>` | Use an absolute size |

## Large batches

Oracle's scripting topic suggests batching saved-search results to 1,000 rows or fewer and wrapping the output in `<pdfset>` so each `<pdf>` block is processed separately.

## Sandbox test matrix

Run each case on a copy of the template:

1. Transaction with zero lines.
2. Transaction with one line.
3. Transaction with enough lines for three pages.
4. A line description longer than a page.
5. A customer name with `&` and `<`.
6. A blank optional field (memo, ship address).
7. A foreign currency transaction.
8. A hidden field on the custom form, if the template reads one.
