---
name: portlet-script-builder
description: Writes and reviews SuiteScript 2.1 dashboard portlet scripts. Covers the four portlet types (Simple List, Inline HTML, Links and Indents, Simple Form), the render(params) entry point, columns and rows, column-aware layouts, deployment and the Custom Portlet setup, refresh and resize from a client script, usage limits, performance, and when a Custom Search portlet or a workbook (Analytics) portlet is the better choice. Use when a dashboard portlet is slow, shows nothing, is missing from the setup list, or someone asks for a custom dashboard widget.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Portlet Script Builder

A portlet script runs every time a user opens a dashboard that contains it. A heavy search or an HTTP call inside `render` slows the home page for every user who has the portlet. Another common failure: the script is uploaded but never appears in the Custom Portlet setup, because the script record has the wrong Portlet Type or no deployment. This skill picks the portlet type, keeps `render` cheap, and decides when no script is needed.

## When to use
- Someone wants a custom dashboard portlet: a list, a few links, an HTML panel, or a small form.
- A portlet is slow, blank, truncated, or missing from the Set Up dropdown.
- A saved search or workbook might already do the job.

## Workflow
1. **Check for a no-code option first.** Saved search results: the Custom Search portlet (results refresh on page load, plus a Refresh link, with Set Up for title, result count and drill-down). Charts, pivots and table views: the Analytics portlet, which shows one workbook visualization. Single numbers and trends: KPI portlets. Links: Shortcuts. Use a script only when you need logic these cannot do, mixed sources, per-column formatting, a form, or custom HTML. See `references/portlet-options.md`.
2. **Pick the portlet type.** The type is set on the script record (Portlet Type field) and decides which Portlet members work.
   - Simple List: `addColumn`, `addRow` or `addRows`, optional `addEditColumn`.
   - Inline HTML: `portlet.html = '...'`.
   - Links and Indents: `addLine({ text, url, align })`.
   - Simple Form: `addField`, `setSubmitButton`.
   All types have `portlet.title`.
3. **Write `render(params)`.** `params.portlet` is the portlet. `params.column` is `"1"` left, `"2"` center, `"3"` right. `params.entity` is the selected customer id on customer dashboards. Use `params.column` to show more columns or rows in the wide center column.
4. **Keep it cheap.** The portlet has a 1,000 unit limit and runs on every dashboard load. Limit rows (Oracle's sample shows 5 in a side column and 15 in the center), select only the columns shown, use `.run().each` and stop by returning `false`, and cache slow aggregates with N/cache (see `n-cache-usage`, TTL 300 seconds or more). No `record.load` in a loop. No external HTTP calls unless cached.
5. **Escape what you print.** `portlet.html` is raw HTML. Escape any record data you put in it (the template has a helper). Do not echo URL parameters.
6. **Create the script record and the deployment.** Upload the file, create the script with the Portlet Type that matches, then deploy. A SuiteApp portlet checks Dashboard SuiteApp on the deployment (it cannot be cleared after saving, and it needs an SVG icon). A normal portlet is added by the user: Personalize > Standard Content > Custom Portlet > Set Up > pick the script. Up to 6 Custom Portlets per dashboard (Oracle's portlet type table).
7. **Refresh and resize.** For a form portlet, a client script (`Portlet.clientScriptModulePath` or `clientScriptFileId`) can call `portlet.refresh()` and `portlet.resize()` from the N/portlet module. They run immediately and cost no units.
8. **Test.** Sandbox. Test as a role with limited permissions, in the left, center and right columns, with zero results, and with 1,000 rows available. Time the dashboard load before and after. Ask the user before deploying to production.

Use `templates/portlet-list.js` for a list and `templates/portlet-html.js` for an HTML panel.

## Rules
- Entry point: `render(params)`. Type tags: `@NApiVersion 2.1` and `@NScriptType Portlet`.
- `addColumn({ id, label, type, align })`: `id` is lower case with no spaces, `type` comes from `serverWidget.FieldType`, `align` from `serverWidget.LayoutJustification`. Oracle's own samples pass plain strings such as `'text'` and `'LEFT'`.
- `addRow({ row })` takes a `search.Result` or an object. Keys in the object must match column ids. `addRows({ rows })` takes an array of either.
- `addEditColumn({ column, showView, link, linkParam, linkParamName })` puts an Edit or Edit/View column to the left of the named column.
- `addLine({ text, url, align })`: `align` is the number of spaces to indent, keep it between 0 and 5.
- Do not delete script parameters of a portlet already on a published dashboard (Oracle warns of inconsistencies).
- `params` is read-only.
- A Custom Search portlet has column limits by dashboard column and a limit of 6 on the Home page. The figures differ between two Oracle pages (see sources), so test yours.
- Do not put secrets or cross-customer data in a portlet. It runs for every user who has it, with that user's permissions applied to the search (verify in your account).
- Portlets can be copied with Copy to Account and managed in SDF.

## Output
1. The portlet script, using the templates, with type, columns and row limit named.
2. The script record settings (Portlet Type) and deployment steps.
3. A units and timing estimate, and the cache plan if any.
4. A note on why a script was needed instead of a saved search or workbook portlet.
5. A line for anything not verified.

## Example
Request: "Show the 10 oldest open invoices on the sales manager dashboard. The saved search portlet cuts the columns."

Answer shape: a Custom Search portlet shows only the first few result columns in a narrow column, so the data is clipped. If the manager's dashboard has a wide center column, try the saved search there first. If not, a Simple List script: the same search, ten rows max, five columns in the center and two in a side column using `params.column`, an `addEditColumn` link to the invoice, and a 300 second cache on the result so a busy dashboard does not rerun it. Deploy in sandbox and check the load time.
