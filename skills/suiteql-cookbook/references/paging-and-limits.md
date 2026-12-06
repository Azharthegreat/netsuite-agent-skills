# Paging and limits for SuiteQL

All numbers below are from Oracle's NetSuite Help Center unless marked.

## In SuiteScript (N/query)

| Call | Rows | Governance | Notes |
|---|---|---|---|
| `query.runSuiteQL(options)` | at most 5,000 results | 10 units | Oracle: "If you need to return more results, use query.runSuiteQLPaged(options) instead." |
| `query.runSuiteQLPaged(options)` | see below | 10 units | Paged. Needs a sort order. |
| `SuiteQL.runPaged(options)` | see below | | Oracle prefers this when you build a `query.SuiteQL` object. |

`runSuiteQLPaged` and `SuiteQL.runPaged`:
- `pageSize`: default 50, minimum 5, maximum 1,000 (the last page can be shorter than 5).
- Maximum 1,000 pages returned.
- Total rows: no limit if the SuiteAnalytics Connect feature is enabled in the account. Otherwise at most
  100,000 results across all pages. With `pageSize: 1000` the 100,000 cap is the one you reach first.
- "You must specify a sorting order in the query definition when using this method to avoid duplicate or
  missing results." Order by a unique column, or by a column plus `id`.
- Results are not cached. If rows change while you page, the set can change under you.
- `asMappedResults()` returns objects keyed by lowercase column name or alias. Oracle notes alias casing is
  not preserved (`AS myID` returns `myid`).

Community reports (not Oracle): `runSuiteQLPaged` and `Dataset.runPaged` can return empty pages between
populated pages. Loop through all pages. Do not stop at the first empty one.

## REST (SuiteTalk REST web services)

`POST https://<account>.suitetalk.api.netsuite.com/services/rest/query/v1/suiteql?limit=10&offset=10` with
header `Prefer: transient` and body `{"q": "SELECT ..."}` (Oracle).
- Oracle: SuiteQL queries can return a maximum of 100,000 results. For more, use SuiteAnalytics Connect with
  the NetSuite2.com data source.
- The response carries `count`, `hasMore`, `offset` and `totalResults`. Loop while `hasMore` is true.
- Maximum `limit` per request: Oracle's SuiteQL page defers to its Collection Paging page and gives no number.
  A third-party connector guide (Workato) lists 1,000 as the maximum. Verify in your account.
- Oracle's page lists no feature or permission prerequisites. Verify the REST Web Services feature and
  the role's permissions in your account.

## In Map/Reduce

`getInputData` can return a SuiteQL query directly, so you do not write paging code. From Oracle's example:
```js
return { type: 'suiteql', query: 'SELECT ... FROM transaction WHERE id = ?', params: [271] };
```
Inspect `context.value` in a sandbox run before you write `map`, because the row shape is not described
on the page used here.

## Other limits worth knowing
- `IN (...)` lists: no more than 1,000 arguments.
- Do not use `SELECT *`. Name the columns. Calculated fields and large text fields (for example item
  `featureddescription`, `storedetaileddescription`, `metataghtml`) cost more.
- Filter on indexed fields (`id`, `lastmodifieddate`) and use `TO_DATE` for dates.
- Avoid `OR` predicates and many joins. Joining the same table several times is slow.
- Oracle: unsupported items include `WITH` clauses, date literals, `LISTAGG`, `DATEDIFF`, `CHARINDEX`,
  `LEFT`, `RIGHT`, `SUBSTRING`, `LCASE`, `UCASE`. Use `INSTR`, `SUBSTR`, `LOWER`, `UPPER`.
- Concatenate with `||`, not `+`.
- Do not mix ANSI and Oracle join syntax in one query. Oracle recommends the Oracle syntax for
  performance. Right outer joins in Oracle `(+)` syntax are invalid, use ANSI for those.
- Square brackets are not supported.
- Sorting a CLOB column compares only the first 250 characters.
- Batch very large reads by id range (for example `id < 10000000`, then `id >= 10000000 AND id < 20000000`)
  as Oracle suggests.
