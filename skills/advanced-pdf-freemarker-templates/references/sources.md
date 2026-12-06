# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- chapter_4453550706.html : Advanced PDF/HTML Templates (chapter)
- section_N2862977.html : Enabling the Advanced PDF/HTML Templates Feature (menu path, FreeMarker 2.3.26, BFO version)
- section_N2863632.html : Advanced Templates Customization in the Template Editor (WYSIWYG and Source Code modes)
- section_4454208098.html : Source Code Editing to Customize Advanced Templates (skeleton, XML rules, Support note)
- section_N2864199.html : Syntax for Advanced Template Fields (body, sublist, joined fields, subrecord limit)
- subsect_163732171457.html : Using FreeMarker to Include NetSuite Data in Advanced Templates (@label, #list, item_index, @list, extra models)
- bridgehead_3785741842.html : FreeMarker Syntax (scriptable templates: field ids, list, ?size, FM:BEGIN and FM:END, message signature)
- subsect_156624108232.html : FreeMarker Formatting Method (nsformat functions)
- subsect_163732214401.html : BFO and FreeMarker: Differences from HTML 4 Specification (nbsp, table widths)
- subsect_163732124124.html : BFO Elements in Advanced Templates (pagenumber, totalpages, macros, pbr, barcode)
- bridgehead_4418819945.html : Adding Page Breaks to Tables (splitting elements, nested table, ?split)
- section_4549515329.html : Setting a Template to Use a Font Unavailable in NetSuite
- section_3957689146.html : Including Images in Advanced Templates (found by search, summary only)
- section_158204583926.html : XML Formatting in Advanced PDF/HTML Templates
- section_159984373188.html : FAQs for Advanced Printing (three-step process, Print Using HTML error, hidden fields, 100 MB limit, no HTML preview)
- section_4351543215.html : Previewing Advanced PDF/HTML Templates (found by search, summary only)
- section_1499441399.html : Error Messages in Advanced Templates (found by search, summary only)
- section_4004681943.html : Advanced Template Tips and Tricks (comparison parentheses, end tag slash, .internalId)
- section_4508822143.html : Using Custom Data Sources for Advanced Printing (has_content guard, JSON rules)
- section_4259402776.html : Using SuiteScript to Apply Advanced Templates to Non-Transaction Records
- section_4453706706.html : Using SuiteScript for Transaction Records (pdfset, 1,000 row batches)

## Not verified

- The BFO version. Section_N2862977 as read here lists BFO 1.2.10 and TinyMCE 7.5.1. A search summary of the same page showed BFO 1.1.70 and TinyMCE 6.8.4. Check the live page and your account before relying on a BFO feature.
- `cellspacing` unsupported and `cellmargin` as the replacement, and the "no size specified" error for a percent body width. Both come from search summaries of Oracle pages, not a full read.
- `@url` on a field. Taken from a search summary of the field syntax page.
- The meaning of `bytes="2"` on the font `<link>`. Oracle's example does not explain it.
- Exact button names and layout of the template editor Preview. Open the editor in your account.
- Whether the "Invalid PDF layout" fix covers every case. Oracle says contact Support if it persists.
- Field ids in `templates/invoice-lines.xml`. Check each in the Records Browser for your record type, including `companyInformation.companyName`.
