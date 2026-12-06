# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4345764122.html : N/search Module (method, enum and object index)
- section_4345171487.html : search.create(options) (parameters, filter and column notes, errors)
- section_4345775360.html : search.load(options) (5 units, standalone search types)
- section_4345776651.html : search.lookupFields(options) (1 unit, return shape, long text truncation)
- section_4345776927.html : search.createColumn(options)
- section_4345777107.html : search.createFilter(options) (joined filter example, 500 character contains limit)
- section_4345782273.html : search.Operator enum
- section_454645935058.html : Column.formula (formulatext, formulanumeric, formuladatetime, formulapercent, formulacurrency)
- section_457160888671.html : ResultSet.each(callback) (4000 results, 10 units, callback returns boolean)
- section_456010986327.html : ResultSet.getRange(options) (1000 per call, 10 units, exclusive end)
- section_4486596158.html : Search.runPaged(options) (5 units, pageSize 5 to 1000, default 50, unique sort warning, 1000 pages, results not cached)
- section_4486609298.html : PagedData.fetch(options) (5 units, index starts at 0, INVALID_PAGE_RANGE)
- section_4486608636.html : PagedData.pageSize
- section_4486558900.html : search.PagedData
- section_N3352288.html : Search Result Limits (1,000 records for N/search, up to 4,000 via a loaded saved search run, text column 4000 bytes)
- section_157072844224.html : SuiteScript 2.1 API Governance (unit table for search and record methods)
- section_4267258486.html : record.load(options) (10 / 2 / 5 units; with `Record.save` at 20 / 4 / 10 a load-and-save is 30 / 6 / 15)

## Not verified

- The string values of `search.Operator` members. Oracle's enum page lists the member names. The skill always uses the enum.
- Whether a single select field from `lookupFields` returns an object or a one-item array. The docs prose and sample disagree. Test in your account.
- The exact ceiling when `each()` meets exactly 4,000 rows and whether more rows exist. Oracle says "up to 4000 results". Use paging to be safe.
- Governance readings from `getRemainingUsage()` around paged searches have been reported as unreliable on community forums. Measure in a sandbox and trust the documented table.
- The riptutorial paged cost formula in `call-comparison.md` is third party. It matches the Oracle table figures.
- The `forEachPaged` helper in the template mutates `searchObj.columns` by replacing the array. It was not run in an account. Test before use.
