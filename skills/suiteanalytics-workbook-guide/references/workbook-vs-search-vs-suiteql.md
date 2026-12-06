# Workbook, saved search or SuiteQL

Oracle does not publish a formal decision table. The rows below combine what Oracle's pages state (marked "Oracle") with judgement (marked "judgement"). Check the judgement rows against your account.

| Question | Workbook | Saved search | SuiteQL |
|---|---|---|---|
| Pivot, chart and dashboard visual from the same query | Yes, built in (Oracle) | Summary and portlet views only (judgement) | No, rows only (judgement) |
| Multilevel joins across record types | Yes, multilevel joins (Oracle) | Joins are one level in the UI (judgement, verify) | Yes, write the joins |
| Join two datasets with no predefined relationship | Dataset linking (Oracle) | No | Write the join or union |
| Field available only in the older search data source | May be missing. Oracle: some record types and fields, including some calculated-value fields, are not ported | Yes | Check the Records Catalog |
| Needs to feed an email, a script, a portlet or an existing process that expects a search | Workbook-based portlets exist (Oracle) | Yes | Via script or REST |
| Rows returned to code | Workbook queries can be built with N/query (Oracle) | `N/search` | `query.runSuiteQL` returns at most 5,000 rows, `runSuiteQLPaged` pages further, REST returns at most 100,000 (see `suiteql-cookbook`) |
| Duplicated rows when joining one-to-many | Yes, you must manage it (Oracle) | Joins behave differently (judgement) | You control grouping |
| Who can build it | Roles with the SuiteAnalytics Workbook permission | Roles with search permissions | Roles with the permissions the script or tool uses |
| Cached data for long loads | Datasets support Cached Data (Oracle: see Optimized Data Refresh) | Not applicable | Not applicable |

## Rules of thumb (judgement)
1. The data is for people to explore: workbook.
2. The data is for a process to consume: saved search or SuiteQL.
3. The same question must also run in a script: write it as SuiteQL once and use the workbook for exploration only.
4. If the workbook cannot find a field you can see in a saved search, check Oracle's Analytics Data Source Changes page and the Records Catalog before assuming the field is gone. It may live under a different record type or name.

## Transaction caution
Oracle says that from 2020.1 joining the transaction, transaction line and transaction accounting line record types behaves differently from a transaction saved search. Do not copy a saved search's transaction criteria into a workbook and assume the counts match. Reconcile one period.
