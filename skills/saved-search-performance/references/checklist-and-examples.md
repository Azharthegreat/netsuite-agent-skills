# Checklist and before/after examples

Work down in order. Change one thing, measure, write the result down. "Measure" means run time and row
count under the same role, on the same data window. The examples give definitions, not timings, because
timings depend on the account.

## 1. Narrow the data
Before: Type is Sales Order. No date filter.
After: Type is Sales Order AND Date on or after a start date (or a relative range that fits) AND Status any of the open statuses.
Why: Oracle's guidance is to run searches over a limited time range. Add every selective standard
filter the business question allows: transaction type, status, subsidiary, date.
Watch: the result set changes. Confirm the window is what the user wants.

## 2. Replace `contains`
Before: Name/ID contains `Penny`
After: Name/ID starts with `Penny` (or Name/ID has keywords `Penny` when the text begins a word)
Why: Oracle names `contains` as one of the most resource-intensive mechanisms and gives these two
replacements. The results can differ, so confirm that the values really start with the text.

## 3. Formula in a filter becomes a native criterion
Before (criteria, Formula (Numeric)): `{today}-{trandate}` less than or equal to `30`
After (criteria): Date on or after a start date 30 days back, or a relative range such as This Month (use the same date field).
Why: Oracle states formula values are computed when the search runs. A native date criterion is
cheaper to evaluate than arithmetic on every candidate row.
Before (criteria, Formula (Text)): `CASE WHEN {status} = 'Pending Fulfillment' THEN 1 ELSE 0 END` = `1`
After: Status any of Pending Fulfillment.
Keep a formula for display only, in a results column.

## 4. Cut columns
Before: 14 result columns, 6 of them joined customer fields (email, phone, sales rep, terms, category,
parent), 3 formula columns referencing joined fields.
After: only the columns someone reads. Move rarely used joined data to a second, narrower search or to a
saved search that runs on demand.
Why: each joined field adds a join, and formulas that reference several joined fields are costly (third-party
guidance, so measure).

## 5. Line level rows
Before (Transaction search, columns include Item and Quantity): no Main Line criterion. The result has a
header row, tax rows and item rows per transaction.
After: Main Line is false, and Tax Line is false, plus Shipping Line and COGS Line criteria if those rows
are not wanted.
Header-only questions: Main Line is true, and no line fields in the columns.
Why: Oracle's community tip on main line says `Main Line = true` returns one row per transaction.

## 6. Heavy fields
- System notes: Oracle advises avoiding them in searches. Store the fact you need in a custom field with a
  User Event script or workflow.
- Long text and HTML fields: leave them out of list searches.
- Text columns in results are limited to 4,000 bytes anyway.

## 7. Use Expressions
Before: (Status is Open OR Customer category is Retail OR Memo contains 'rush')
After: split into separate searches and combine in the script, or keep the OR group on a single field
with `any of`.
Why: Oracle documents the feature (parentheses, And/Or, Not) and notes it disables inline editing. It does
not describe performance. An OR over unrelated fields tends to defeat narrowing, so measure.

## 8. Summary versus detail
Before: summary search grouping by Customer, Item, Location, Sales Rep, Date and Memo, with six summed
columns.
After: group by the smallest set that answers the question (for example Customer and Month), and
move the detail view into a separate search that takes a Customer available filter.
Why: every extra Group column multiplies groups. Fewer groups means less work and fewer rows to send.

## 9. Available Filters
Available Filters let users add criteria on the results page. Give them defaults that are narrow (a
date range) and keep the list to fields people use. A filter with a wide default costs the same as having
no criterion. Measure with the default values.

## 10. Reading the search from a script
Before:
```js
const results = search.load({ id: 'customsearch_example' }).run();
results.each((r) => { /* work */ return true; });   // stops at 4,000 results
```
After:
```js
const paged = search.load({ id: 'customsearch_example' }).runPaged({ pageSize: 1000 });
paged.pageRanges.forEach((range) => {
  paged.fetch({ index: range.index }).data.forEach((r) => { /* work */ });
});
```
Oracle: a `ResultSet` holds at most 4,000 results and Oracle directs larger sets to `runPaged`. A paged
search needs a sort order and returns at most 1,000 pages. `runPaged` costs 5 usage units. Check the
`fetch` argument form in the current N/search reference before copying, because Oracle's N/search and
N/query pages show it differently.

## 11. Schedule the heavy run
- Saved search email schedule (Email subtab): runs at 2 a.m. Pacific time on the chosen dates.
- Scheduled reports for slow reports.
- Do not rerun a slow report while the first run is in progress.

## 12. Move it
| Situation | Move to |
|---|---|
| Result needed inside a script, more than 4,000 rows | `runPaged` on the search, or SuiteQL with `runSuiteQLPaged` |
| Per-record processing of tens of thousands of rows | Map/Reduce with a search or SuiteQL as `getInputData` |
| Joins across many tables, aggregation, or custom SQL | SuiteQL (see `suiteql-from-saved-search`) |
| Someone needs the data delivered, not browsed | scheduled saved search email or a scheduled script export |
| More than 100,000 rows total | SuiteAnalytics Connect (Oracle's limit for REST and paged SuiteQL) |

Before: saved search with 5 joins and a summary, 40,000 detail rows behind it, run from a portlet.
After as SuiteQL (illustrative, adapt to your fields):
```sql
SELECT BUILTIN.DF(t.entity) AS customer, SUM(t.foreigntotal) AS total
FROM transaction t
WHERE t.type = 'CustInvc'
  AND t.trandate >= TO_DATE(?, 'YYYY-MM-DD')
GROUP BY BUILTIN.DF(t.entity)
ORDER BY SUM(t.foreigntotal) DESC
```
The SuiteQL version keeps only the columns it needs, filters on a date, and groups once. It is not
automatically faster. Check it with the same measurements and compare the totals with the search.

## SuiteQL specific checks (Oracle's best practices)
- Name columns, no `SELECT *`.
- Avoid `OR`, deep subqueries and repeated joins to the same table.
- Filter on `id` or `lastmodifieddate` for incremental reads and wrap dates in `TO_DATE`.
- Use the same type on both sides of a date comparison (`TO_DATE` with `TO_DATE`).
- `TOP n` can force the full result to be evaluated. Filter on an indexed field such as `id` instead.
- Split a very large read by id ranges.
- Calculated fields (for example `customer.oncredithold`) and large text fields affect speed.

## What to write in the report
| Step | Change | Run time before | Run time after | Rows before | Rows after | Same rows? |
|---|---|---|---|---|---|---|
