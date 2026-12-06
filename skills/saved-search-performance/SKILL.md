---
name: saved-search-performance
description: Diagnose a slow NetSuite saved search or SuiteQL query with an ordered checklist (criteria, formula fields, "contains" filters, joined fields, summary vs detail, Use Expressions, date ranges, main line filters, available filters) and decide when to move to SuiteQL, Map/Reduce or a scheduled export. Use when a user says "saved search times out", "search takes minutes to load", "dashboard portlet is slow", "search hits 4000 results" or "how do I speed up this search".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Saved search performance

A saved search that took two seconds in the first month takes two minutes a year later, then starts
timing out on a dashboard, and someone adds more columns to "fix" it. Almost every slow search has one or
two causes that show up in its criteria or columns. This skill finds them in a fixed order, changes one
thing at a time, and measures after each change.

## When to use
- A saved search, report, dashboard portlet or script search is slow, times out or hits a row ceiling.
- A SuiteQL query is slow and the user wants to know why.
- Someone asks whether a search should become a SuiteQL query or a scheduled export.

Not for: translating a search to SuiteQL line by line (use `suiteql-from-saved-search`).

## Workflow
1. Collect the definition: search type, every criteria row (with joins and Use Expressions groups), every
   result column (summary type, formula, joined field), sort, available filters, who runs it and where
   (list, dashboard, script, scheduled email). Stop and ask if you only have a description. You cannot
   diagnose what you cannot read.
2. Measure the baseline. Note run time, row count and where it is slow (first load, after sort, only
   with a filter). If the account has the Application Performance Management (APM) SuiteApp, use its
   Search Performance Analysis and Details dashboards. Oracle documents these for analysing slow searches.
   Without APM, time the run in a script with the same role, using `search.create(...).runPaged({pageSize: 1000}).count`
   as the row count. Never change production searches to test. Work on a copy or in sandbox.
3. Work down the checklist in `references/checklist-and-examples.md`, in order, one change at a time:
   1. Narrow the data: add a date range and other selective standard filters (type, status, subsidiary).
   2. Replace `contains` with `starts with` or `has keywords`.
   3. Move formula criteria out of the filter and into native criteria.
   4. Cut result columns, especially joined fields and formula columns that reference joins.
   5. Fix line-level rows: set Main Line and Tax Line criteria on purpose.
   6. Drop system notes, long text and unneeded joins.
   7. Simplify Use Expressions that OR unrelated fields.
   8. Reconsider summary versus detail and the number of group columns.
   9. Check Available Filters defaults.
   10. Fix how a script reads the search (paging, 4,000 and 1,000 limits).
   11. Move heavy runs off the interactive path (scheduled search, scheduled email).
   12. Decide whether it belongs in SuiteQL, Map/Reduce or an export.
4. After each change re-measure and record: change, run time, row count, same results or not. If the
   result set changed, say so and ask whether that is intended. A faster search that returns different
   rows is a bug, not a fix.
5. Stop when the target is met. Do not keep tuning. Report what each change bought.
6. If nothing helps, collect the definition and measurements and advise a NetSuite support case
   (Oracle's help recommends this after APM analysis).

## Rules
- Oracle's search guidance: `contains` is one of the most resource-intensive conditions. Use
  `starts with`, or `has keywords` when the match begins a word. Run searches over a limited time range
  ("smaller is always better"). Avoid system notes in searches. For logic based on record history, store the
  fact in a custom field instead.
- Formula values are calculated when the search runs (Oracle), so a formula filter is evaluated per row
  instead of narrowing on a stored field. Treat it as a likely cause and measure. Prefer native criteria for
  filtering and use formulas in result columns.
- Do not mix aggregate and non-aggregate functions in one formula. Use internal field ids in formulas,
  because labels change with the user's language.
- Formula (Text) fields display plain text. Oracle advises Formula (HTML) when markup is needed.
- `Use Expressions` adds parentheses and And/Or and turns off inline editing on lists that use the search.
  Oracle documents the behaviour only. A group joined by OR across different fields tends to widen
  the scan, so measure it before and after.
- Main Line: on a Transaction search, `Main Line = true` returns one row per transaction. Line fields
  (item, quantity) need `Main Line = false`. Mixed settings return header, tax and cost rows together.
- Result ceilings in scripts (Oracle): a `ResultSet` holds at most 4,000 results, so `each` stops there, and
  Oracle's Search Result Limits page says N/search results are limited to 1,000 records for searches run in
  scripts, with up to 4,000 for a loaded saved search run with `run()`. `Search.runPaged` takes a page size
  of 5 to 1,000, returns at most 1,000 pages and needs a sort order. These ceilings limit reading, they do
  not make the database faster.
- Text columns in search results are limited to 4,000 bytes.
- Do not rerun a slow report repeatedly while the first run is still going. Oracle warns that concurrent
  runs cause significant performance issues.
- Scheduled saved search emails run at 2 a.m. Pacific time on the dates chosen (Oracle). Use them for long searches
  that people only need delivered.
- Do not rely on an "indexed fields" list for saved search filters. Oracle does not publish one for
  searches. Standard fields such as transaction date, type and status are the usual selective filters
  (Oracle community SuiteTip). Measure.
- SuiteQL is not automatically faster. Oracle's SuiteQL best practices say to avoid `SELECT *`, `OR`
  predicates, many joins and unfiltered `TOP`, and to filter on indexed fields such as `id` and
  `lastmodifieddate`.

## Output
- A findings table: check, what you saw, change made, before and after run time and row count.
- The final search definition or SuiteQL, and what behaviour changed (rows, columns, sort).
- A recommendation: keep as a saved search, move to SuiteQL or Map/Reduce, or schedule it. Include the
  limit that decided it (4,000, 1,000 per page, 5,000 for `runSuiteQL`, 100,000 total for paged SuiteQL).

## Example
Request: "Our 'All open orders' search takes 3 minutes on the dashboard."

Findings: no date filter, `Name contains 'ltd'`, one formula criterion
`{today}-{trandate} < 90`, and 14 result columns of which 6 are joined customer fields.
Changes, in order, each measured: add `Date on or after` a start date that covers 90 days, plus `Type is Sales Order` (rows drop),
replace `contains` with `starts with`, delete the formula criterion because the date filter replaces it,
remove 5 unused joined columns. Report the numbers for each step. Say that the row set can change: `starts
with` is narrower than `contains`, and the date filter must use the same date field the formula used.
Recommend a scheduled email for the 8,000 row export that finance still wants.

## Files
- `references/checklist-and-examples.md`: the checklist with before and after definitions and queries.
- `references/sources.md`.
