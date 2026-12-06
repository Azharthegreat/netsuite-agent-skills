---
name: saved-search-summary-and-highlighting
description: Builds NetSuite summary saved searches (Group, Count, Sum, Minimum, Maximum, Average), separates standard criteria from summary filters, adds conditional highlighting, sets Available Filters, and configures email alerts, scheduled email, audience and sharing, with the limits Oracle documents. Use when someone asks for "a count per customer", "total by sales rep", "filter on the sum", "summary criteria", "find duplicates", "highlight overdue rows", "email me this search every Monday", "alert when a record matches", "who can see this saved search", or why a summary search or its email is wrong.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Saved Search Summary and Highlighting

Summary searches fail in quiet ways. A Group is missing so nothing rolls up. A criterion that should have been a summary filter removes the rows before they are counted. A highlight rule uses a summary type that does not match the column, so it never fires. A scheduled email goes to the owner because the recipient list was left empty, or an alert sends record details to people who cannot open the record. This skill builds the search in a fixed order and treats anything that sends email or shares data as a stop point.

## When to use
- A search must roll up rows: counts, totals, minimums, maximums, averages, duplicates.
- A rule such as "total over 100,000" must filter or colour the grouped rows.
- A saved search must email results on a schedule or alert people when records match.
- Someone asks who can see, run or edit a saved search.

Not for: formula syntax (`saved-search-formula-cookbook`), slow searches (`saved-search-performance`), or SuiteScript search code (`n-search-patterns`).

## Workflow
1. **Define the output.** Who reads it, where (list, dashboard, email, export, script), detail rows or rolled-up rows, and what one row means. Stop and ask if "one row" is unclear.
2. **Set standard criteria first.** These filter rows before any rolling up. Add date range, type, status, subsidiary, and in transaction searches set Main Line deliberately. Do not move these into summary filters.
3. **Choose the Group columns.** On Results, set Group on the field to roll up by. Without a Group, no other summary type works. A field can drill down when grouped only if it also appears by name in the Criteria standard field list. Group a date field to group by day, because results used to be grouped by time stamp.
4. **Add the measures.** Count (usually on a name or ID field), Sum, Minimum or Maximum (amounts, and earliest or latest dates), Average. To return one field's value based on another field's lowest or highest value, use Minimum or Maximum with When Ordered By Field. Check Show Totals if totals are needed on drilldown pages.
5. **Add summary filters if needed.** Criteria > Summary subtab. Choose the Summary Type and Field that match the Results column, click Set Description, enter the value. These filter the rolled-up result, such as "Sum of amount greater than 5,000" or "Count greater than 1". They only work on fields that have a summary type.
6. **Highlighting.** Highlighting subtab, Highlight If for rows or Highlight If (Summary) for grouped results. Build conditions from fields, formulas or joined fields. Set image, text colour, background colour, bold and a legend description. See Rules for matching and priority.
7. **Available Filters.** Add the filters viewers may change, set a label, and use Show in Filter Region when they should appear above the results. Do not rely on them to protect data.
8. **Audience.** Decide Public, or a list of roles, departments, subsidiaries, groups, employees and partners, and whether the audience may edit.
9. **Email.** Decide scheduled email, alert, or neither. Set recipients (specific, or from results), content, attachment format and "send if no results". Test to the user's own address first. Ask before enabling any alert or schedule in production: it sends email to real people.
10. **Check cost.** Summary and formula columns add work. Use criteria to narrow data first, then see `saved-search-performance`.
11. **Verify** with three groups checked by hand against a detail view, one highlight rule tested on a row that should and one that should not match, and one email run to the user.

Tables, worked configurations (duplicates, latest order, overdue counts) and the email and audience option lists are in `references/search-setup-reference.md`.

## Rules
- A summary results page shows only fields that have a summary type. Other fields appear in the detail view that opens when you click a group.
- Criteria on the Standard subtab filter rows before roll-up. Summary filters apply to rolled-up values. Oracle does not state the evaluation order. The behaviour is like SQL HAVING: treat that as an analogy.
- Filtering on a multi-select related record type or a multi-select field from one as a summary filter may duplicate results, and Oracle lists no workaround. KPIs cannot use summary filters.
- A custom KPI built on a saved search over several date ranges needs a search with only one field that has a summary type.
- Highlighting: a condition has one or more filters, and a result that matches any filter is highlighted. Conditions are evaluated in order, the first match has highest priority, and options a winning condition leaves unset are filled by later matching conditions.
- Summary highlighting needs a summary type on the field, and the type chosen in the condition must match the one on Results.
- Greater Than highlights only the period being evaluated. Magnitude Greater Than highlights both periods compared.
- Highlight colours the whole row. Community posts ask for single-column highlighting and Oracle's page offers none. A Formula (HTML) column with coloured text is the usual workaround (see the cookbook): verify in your account.
- Oracle states no maximum number of highlight conditions.
- Scheduled email and alerts need at least Create level of the Publish Search permission. The Audience subtab and Public box need the same.
- Alerts and scheduled email share one recipient list. If both are enabled, recipients get both.
- Sender is the search owner's address unless another default or content setting is defined.
- Saved search emails are limited to 10,000 rows. Emails over 5 MB or 10,000 rows are truncated with a note. CSV is the most compact format. Options: within message, CSV, Excel, Tableau workbook.
- One scheduled saved search runs at a time per user, up to 200 at once per account. Extra searches at the same time are held and can block scheduling, so stagger start times.
- An inactive search sends nothing. Disable "Send if No Results" on the Email subtab to skip empty emails. Scheduled emails do not run in Release Preview.
- Alerts are not personalised and do not trim results by the recipient's role, so recipients may see details of records they cannot open. Use explicit criteria such as Subsidiary. Avoid `-Mine-` and `-My Team-` criteria, which can stop alerts or behave unexpectedly. Add Internal ID as a column if it is needed in the alert.
- Public gives all users run and view. Only administrators and the owner edit unless Allow Audience to Edit is checked. If you pick both roles and departments, a user must match both. Other combinations need one match.
- Customers, vendors and most partners cannot open saved searches, even public ones. Do not make a search with sensitive data public.
- Audience members see the search in lists only if they are in the audience. The Roles subtab controls where results appear as a view.
- Use placeholders in shared files. Do not paste real recipient addresses, search names or IDs.

## Output
1. **Search definition:** type, criteria rows, Group and measure columns with summary types, summary filters, sort.
2. **Highlight rules** in priority order, with colours and legend text.
3. **Available filters** and **audience** with the reason for each.
4. **Email plan:** scheduled, alert or neither, recipients, format, schedule, owner as sender, test plan. Marked "needs approval before production".
5. **Performance notes:** what narrows the rows, what adds cost.
6. **Not verified:** items for the user to check in their account.

## Example
Request: "Show customers with more than one order this quarter, red if their total is over 100,000, and email the sales manager every Monday."

Answer shape: a transaction search with standard criteria (Main Line true, date within this fiscal quarter, type sales order). Results: Group on customer, Count on internal ID, Sum on amount. Summary filter: Count of internal ID greater than 1. Highlight If (Summary): Sum of amount greater than 100,000, background red, legend "Over 100,000", summary type matching the column. Audience: the sales manager role only. Scheduled email: Monday, CSV, recipient the manager, owner as sender, Send if No Results off. Tell the user the schedule and recipient need their approval, send a test to their own address first, and list the quarter filter's exact name as verify in your account.
