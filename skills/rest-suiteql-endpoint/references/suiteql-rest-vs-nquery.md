# SuiteQL over REST versus N/query

Numbers are from Oracle's Help Center unless marked.

| Question | REST `POST /services/rest/query/v1/suiteql` | `N/query` in SuiteScript |
|---|---|---|
| Who calls it | A program outside NetSuite | A script inside NetSuite |
| Auth | OAuth 2.0 (preferred) or TBA, integration record, role | The running script's user and role |
| Entry | JSON body `{"q": "...", "params": [...]}`, header `Prefer: transient` | `query.runSuiteQL`, `query.runSuiteQLPaged`, `SuiteQL.runPaged` |
| Rows per call | Page size by `limit` (default for collections 1000, SuiteQL maximum not stated by Oracle, reported 1000) | `runSuiteQL`: 5,000 results. `runSuiteQLPaged`: page size 5 to 1,000, default 50, at most 1,000 pages |
| Total ceiling | 100,000 results | 100,000 results without SuiteAnalytics Connect, no limit with it (paged call) |
| Beyond the ceiling | SuiteAnalytics Connect (NetSuite2.com) or key-range slices | Same, or key-range slices |
| Paging control | `limit`, `offset` (offset divisible by limit), `hasMore` documented for record collections | Page objects, `pageRanges`, iterator |
| Bound parameters | `params` array, anonymous `?` (Oracle 2026.2 notes) | `params` option |
| Async | Not supported in the query service | Run inside a Map/Reduce `getInputData` (`type: 'suiteql'`) or a scheduled script |
| Cost model | Counts against account concurrency, 15 minute request timeout | Governance units (`runSuiteQL` and `runSuiteQLPaged` are 10 units in the sibling cookbook's notes), script type limits |
| Sorting | A unique `ORDER BY` avoids duplicates and gaps | Oracle requires a sort order for the paged method |
| Result shape | `items` of row objects | `asMappedResults()` or result iterators, lowercase column keys |
| Typical use | ETL, reporting, test harnesses, middleware | Scripts that read data, Map/Reduce inputs, Suitelets |

## Practical consequences
- Moving a script query to REST: keep the SQL, add a unique `ORDER BY`, replace the page loop with `limit`/`offset`, and
  expect a different permission set (the integration role, not a person).
- Row values in REST items may arrive as strings (Oracle's sample shows `"count": "143"`), so convert types in the client.
  (verify in your account)
- The SQL rules are the same in both places: Oracle SQL syntax recommended, no square brackets, no `SELECT *` on wide
  tables, `||` to concatenate, avoid unsupported functions (see `suiteql-cookbook` for the list).
- REST is an HTTP call per page, so a 100,000 row export is about 100 calls at 1000 rows. Plan the retry and the
  concurrency cap accordingly.

## SuiteQL limitations that apply in both
- You cannot mix SQL-92 and Oracle SQL syntax in one query.
- Square brackets are not supported.
- Converting SQL-92 can cause timeouts that cannot be fixed operationally, so write Oracle syntax.
- Table and alias casing in results can vary and can change after a release.
- Sorting on a CLOB column compares only the first 250 characters.
- Analytic APIs do not return data from some custom fields (for example UI subtab fields on a custom transaction body field).
- `BUILTIN.HIERARCHY(PARENT, 'LEVEL')` can return inconsistent results in one documented case.
