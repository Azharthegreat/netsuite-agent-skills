---
name: suiteanalytics-workbook-guide
description: Guides the design of SuiteAnalytics Workbook analyses: datasets and root record, joins and the row duplication they cause, criteria filters, formula fields versus calculated measures, pivot tables, charts, linked datasets, sharing and permissions, and when a saved search or SuiteQL is the better tool. Use when a workbook total is wrong or inflated, a pivot does not match a saved search, a user asks "workbook or saved search", or someone cannot see or edit a shared workbook.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteAnalytics Workbook Guide

Workbook looks like a saved search with charts, and that is where most mistakes start. A dataset that joins transactions to transaction lines repeats every header amount once per line, so the pivot total is several times too high. A formula field is used for a ratio that has to be computed after aggregation. A workbook is rebuilt from a saved search and the fields are not there. This skill sets the dataset up so the numbers are right and picks the right tool before anyone builds anything.

## When to use
- A pivot or Data Grid total is higher than the same figure from a report or saved search.
- Someone asks whether to build a workbook, a saved search or a SuiteQL query.
- A saved search must be recreated in Workbook and fields or joins are missing.
- A workbook is shared and the recipient cannot edit it, cannot see a field, or cannot export.
- A ratio, variance or percentage is needed in a pivot.

## Workflow
1. **State the question as measures and dimensions.** Measures are the numbers (amount, quantity). Dimensions are how to slice them (customer, month, item). Write the grain: one row per what? Header or line? If the grain is unclear, stop and ask.
2. **Choose the tool** with `references/workbook-vs-search-vs-suiteql.md`. Short version: Workbook for ad hoc pivots, charts and multilevel joins on record types the analytics data source has; a saved search when the fields you need are not in the analytics data source yet (Oracle says some record types and fields, including some calculated-value fields, have not been ported) or the result feeds a portlet, email or script that expects a search; SuiteQL when a script, REST client or developer needs rows as data.
3. **Pick the root record type** at the grain from step 1. The root decides which record types you can join. Open the Dataset Builder, choose the root, and look at the Records list before adding anything.
4. **Add fields and joins one at a time.** Before each join ask: is the relationship one-to-many or many-to-many? Transaction to transaction line is one-to-many, so a header amount is repeated per line. Account to subsidiary is many-to-many. Oracle warns that aggregates over duplicated source fields are inaccurate in the Data Grid summaries and in pivot totals and grand totals. Filtering on a one-to-many record type's field duplicates rows even if that field is not in the grid. Prefer to aggregate line amounts, not header amounts, once lines are joined.
5. **Keep joins few.** Oracle says you can join as many record types as you want but more than ten can hurt performance. Remove joins that only serve a field nobody uses.
6. **Set criteria filters in the dataset** for anything every visualization needs (date range, subsidiary, status). Filters set only on a pivot affect that pivot alone.
7. **Decide formula field or calculated measure.** A formula field lives in the dataset and evaluates row by row. A calculated measure lives in the workbook and works on aggregated results. A ratio such as profit divided by sales must be a calculated measure. See `references/formulas-and-measures.md`.
8. **Build the pivot or chart.** Put the grain-level fields in Rows or Columns, numeric fields in Measures, and set each field's summary type. If you need two datasets side by side (for example quota against actual) use dataset linking, which aggregates before combining, rather than a join.
9. **Reconcile before sharing.** Compare one total with the matching standard report or saved search for the same period and subsidiary. If they differ, check for join duplication first, then for criteria that differ, then for currency conversion (Oracle: from 20.1, conversion and consolidation are not available in the Dataset Builder Data Grid without a custom formula field, but are available in a workbook visualization).
10. **Share on purpose.** Use Share inside the workbook or dataset, choose users or roles, and tell recipients they cannot edit the original, only save their own copy. Check the recipients' roles can see the record types and fields (see Rules).

## Rules
- Fields available in a workbook depend on enabled features and the viewer's role. Oracle gives the example that the Invoice permission is needed to use the invoice record type.
- Only fields in the Data Grid can be used in tables, pivots and charts. Removing a Data Grid field removes it from every visualization built on that dataset, which can break them.
- Save the dataset before you save the workbook that uses it.
- Dataset edits flow to every workbook that uses it. Visualization edits stay in that visualization.
- Only a dataset's owner or a user with the Analytics Administrator permission can edit or delete it. Deleted workbooks and datasets cannot be recovered, so give that permission to few people. It does not widen record-level data access, and it does not itself grant access to Workbook (the role also needs the SuiteAnalytics Workbook permission).
- Pivot filters (Top 10, value, date) change only that pivot. With linked datasets, apply the filter to the matching field in each dataset.
- Linked datasets: each needs at least one common field with the same values and data type (cast with a custom formula if types differ). Table views cannot use linked datasets, only pivots and charts.
- CSV export of a pivot does not include percentages, currency symbols, totals, conditional formatting or layout options. Exporting a dataset to CSV needs the Exports Lists permission at Create level or higher.
- Exported text values are wrapped in double quotes, and values starting with `-`, `+`, `=`, `@`, tab or end-of-line get a leading apostrophe (CSV injection protection).
- Known gaps from Oracle's list (full list in `references/known-limitations.md`): audit trail and execution log record types hold data only from 2019.2 and earlier; you cannot manually disconnect a dataset from a workbook; sorting on a CLOB field looks at the first 250 characters only; SuiteScript analytic queries cannot filter by record types such as invoice.
- Workbook queries can also be built in scripts with the N/query module, and a dataset can be exported as SuiteQL text (the dataset export option "Export dataset to SuiteQL TXT"). Treat the exported text as a starting point and test it before using it in a script.
- If the Analytics tab is missing, check the role (Oracle notes employee center and partner center roles may not see it) and that Workbook is enabled. Verify in your account.

## Output
1. The recommendation: workbook, saved search or SuiteQL, with the one reason.
2. The dataset design: root record, joins with their cardinality, criteria, formula fields.
3. The pivot or chart design: rows, columns, measures with summary type, calculated measures.
4. The reconciliation check and its result, or the exact comparison the user should run.
5. Sharing notes: who gets it, what their role needs.
6. A line for anything not verified.

## Example
Request: "Our workbook shows sales of 1.2 million for March but the saved search says 400 thousand."

Answer shape: the dataset root is Transaction and Transaction Line was joined to show item names. Each transaction's header total is now repeated once per line, so the grand total is roughly the sum of header amounts times line counts. Fix by changing the root and grain to the line level and summing the line amount, or by removing the line join and using item information a different way. Reconcile one transaction first: it should appear once in the Data Grid with one total, then compare the month total with the saved search. Report that the saved search and workbook may still differ if they treat posting, tax or shipping lines differently, and say which comparison was run.
