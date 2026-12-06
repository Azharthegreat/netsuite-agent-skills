# Summary types, highlighting, email and sharing: setup reference

Source pages are in `sources.md`. Where a statement is not from an Oracle page it is marked.

## Summary types

| Summary Type | Returns | Typical use |
|---|---|---|
| Group | rolls rows up by the field. Not available for fields that cannot be grouped | customer, sales rep, item, a date |
| Count | number of results for the column | count of internal ID or name per group |
| Sum | total of the column's values | amounts per customer |
| Minimum | lowest amount or earliest date | first order date |
| Maximum | highest amount or latest date | last order date |
| Average | mean of the column's values | average order value |
| Minimum or Maximum with When Ordered By Field | a value from one field based on the lowest or highest value of another | the amount of the latest order |

Notes:

- Group is required for the others to roll up.
- The summary page lists each Group value. Clicking a value opens the detail rows.
- Show Totals on the Results subtab adds subtotals to drilldown pages.
- Not documented on the pages read: Count Distinct and Percent Of. Do not offer them without checking the Summary Type list in your account.

## Criteria versus summary filters

| | Standard criteria | Summary filter |
|---|---|---|
| Where | Criteria > Standard subtab | Criteria > Summary subtab |
| Applies to | each row before roll-up | rolled-up values of fields that have a summary type |
| Example | Main Line is true, date within this quarter | Sum of Amount greater than 5,000. Count of Internal ID greater than 1 |
| Setup | field, comparison, value | choose Summary Type and Field matching Results, Set Description, enter value and search logic |
| Limits | | multi-select related record filters may duplicate. KPIs cannot use them |

## Worked configurations

Field IDs differ by search type: verify in your account.

| Goal | Search type | Group | Measures | Summary filter |
|---|---|---|---|---|
| Customers per sales rep (Oracle's example) | Customer | Sales Rep | Count of Name | none |
| Total balance per sales rep (Oracle's example) | Customer | Sales Rep | Sum of Balance | none |
| Orders and total per customer | Transaction | Customer | Count of Internal ID, Sum of Amount | Count greater than 1 |
| Duplicate emails | Customer | Email | Count of Internal ID | Count greater than 1 |
| Last order date per customer | Transaction | Customer | Maximum of Date | none |
| Amount of the latest order | Transaction | Customer | Maximum of Amount, When Ordered By Field = Date | none |
| Overdue count by subsidiary | Transaction | Subsidiary | Sum of a Formula (Numeric) `CASE WHEN {duedate} < {today} THEN 1 ELSE 0 END` | Sum greater than 0 |

## Highlighting

Options: image (or Icon Picker), text colour, background colour, bold, legend description. Subtabs: Highlight If, and Highlight If (Summary) when a summary type exists.

Steps in order: Highlighting subtab, Set Options next to Condition, optionally Use Expressions, add one or more filters (field, formula, or joined field), Set, choose image and colours, Description, Add, repeat, Save.

Priority example (Oracle): conditions "Name starts with X" black, "Name starts with A" green, "Email starts with N" red and bold. A row with name Adam and email No@example.com shows green (first match) and bold (the third supplies bold, the earlier matches left it unset).

Oracle's summary example: highlight customers with total sales over 100,000 in red using Sum of Net Amount in a sales transactions search.

## Available filters

- Criteria exclude records. Available Filters add optional filters viewers can change, and some features such as KPI scorecards use them.
- Filters can appear as dropdowns or multi-select boxes, with a custom label.
- Show in Filter Region puts a filter above the results. For a custom KPI across date ranges a date field must be an available filter, and Show in Filter Region is not needed for that.
- My Preferred Search Form is a checkbox on this subtab (reported in Oracle search results: verify in your account).
- Community reports an error when the same fields are used as expression-builder criteria and as available filters. Verify in your account.

## Email

Where: Email subtab. Needs Create level of Publish Search, or Administrator.

| Item | Scheduled email | Alert |
|---|---|---|
| Purpose | send results on a schedule | notify targeted users when records match |
| Enable | Send Emails According to Schedule | alert setup (page not read here: verify in your account) |
| Recipients | Specific Recipients (user or group, optional Bcc) and Recipients from Results (a result field such as Sales Rep) | shared with scheduled email |
| One email per result | disable Summarize Scheduled Emails | |
| Content | From, Subject, Introduction, Single-Record Results text with `{fieldID}` and `<%=formula%>`, Include View Record Link | customize message |
| Attachment | within message, CSV, Excel, Tableau workbook. Not for single-record results | CSV or Excel |
| Row limit | 10,000 rows. Over 5 MB or 10,000 rows is truncated with a note | same |

Schedule options: Single Event, Weekly (the start date must fall on a ticked day), Monthly (day number or ordinal weekday, and the start date must match). Also Start Time and End By or No End Date.

Behaviour:

- One scheduled saved search runs at a time per user, 200 at once per account. Others at the same time are put on hold. Stagger times.
- An inactive search sends nothing.
- Scheduled emails in production do not run in Release Preview.
- Send if No Results: turn off to skip empty emails.
- Search result summaries mention 2 a.m. Pacific as a fixed run time for scheduled searches. Oracle's scheduled email page does not state a time zone. Verify in your account.
- Alert limitations (Oracle): the Show Internal IDs preference does not apply, so add Internal ID as a column. Alerts are not personalised. Recipient access is not enforced. `-Mine-` and `-My Team-` criteria may stop alerts. If subsidiary separation is needed, make one search per subsidiary with an explicit Subsidiary filter.
- For exceptionally long searches Oracle suggests persisting search results.

## Audience and sharing

| Audience option | Notes |
|---|---|
| Public | all users can run and view. Dims the role fields. Clear Public to pick specific roles |
| Internal Roles, External Roles | Select All for internal. Specific roles for external |
| Departments, Subsidiaries (if available), Groups | one or more |
| Employees, Partners | one or more, or Select All |
| Allow Audience to Edit | members can save under the same name. Otherwise they must Save As |

Matching: roles plus departments means a user must be in both. Other mixes need one match. If many roles do not show in the dropdown, raise Maximum Entries in Dropdowns at Home > Set Preferences, General subtab.

Visibility: only audience members and administrators see the search in search lists, and audience also limits its appearance in other lists, sublists, portlets and forms. The Roles subtab sets where the search results appear as a view (reported in Oracle search results: verify in your account).

Warning from Oracle: if the search has sensitive data, do not make it public.

## Performance notes

- Oracle: contains is one of the most resource-intensive conditions, run searches over a limited time range, avoid system notes. See `saved-search-performance` for the full ordered checklist.
- Every column with a formula or joined field adds work per row. Add Group and measure columns only for what the reader needs.
- The summary rolls up after rows are read. Narrow the rows with standard criteria: that is the cheap place to filter. The ordering of summary filters in the engine is not documented.
- Oracle points to Application Performance Management for analysing slow searches.
