---
name: n-search-patterns
description: Writes and reviews SuiteScript 2.1 searches with N/search. Covers search.create filters, columns, joins and formula columns, loading saved searches, runPaged with pageSize up to 1000, getRange (1000 per call), ResultSet.each (4000 results), search.lookupFields for one record, the unique sort that paging needs, and governance units per call. Use when a search returns only 1000 or 4000 rows, a script runs out of usage on a search loop, a filter silently matches nothing, or someone asks which of runPaged, getRange, each and lookupFields to use.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# N/search Patterns

A search that works on 200 rows in sandbox returns the wrong rows or runs out of usage in production. The usual causes: `each()` stops at 4,000 results without an error, `getRange` was called without a second window, a paged search has no unique sort so rows repeat or vanish, a filter value of the wrong type is ignored instead of rejected, or `record.load` was used to read one field. This skill picks the right call, sets the search up, and prices it in governance units before it runs.

## When to use
- A search result count is exactly 1,000 or 4,000.
- A scheduled or Map/Reduce script exceeds its usage limit while reading search results.
- A filter or join returns everything, or nothing.
- A script loads whole records to read one or two fields.
- A saved search must be reused from script with extra filters.

## Workflow
1. **Decide the size.** One known record: `search.lookupFields`. Under 1,000 rows: `run().getRange`. Unknown or large: `runPaged`. Do not choose `each()` for anything that could pass 4,000 rows.
2. **Build the search.** Use `search.create` with `type`, `filters`, `columns`. Use `search.Operator` and `search.Type` enums, not hand-typed strings. For a saved search use `search.load({ id })` and push extra filters onto `filters` (see `templates/paged-search.js`).
3. **Set a unique sort when paging.** Oracle says `runPaged` needs "a unique and unambiguous sorting order" or rows can duplicate or go missing. Add `internalid` ascending as the last sort column (`sort: search.Sort.ASC`). Sort order set on a column object is fixed once created, so build a fresh column for each search.
4. **Pick the page size.** `pageSize` ranges 5 to 1000 and defaults to 50. Use 1000 for bulk reads. Each page fetch costs units, so fewer, larger pages are cheaper. Oracle states a maximum of 1000 pages per paged search, so size the pages for the expected row count.
5. **Price it.** Units for the pattern: `search.create` and `Search.run()` none, `search.load` 5, `runPaged` 5, each `PagedData.fetch` 5, each `ResultSet.each` call 10, each `ResultSet.getRange` call 10, `search.lookupFields` 1. Add the work done per row: `record.load` costs 10 (transaction), 2 (custom record) or 5 (other). Compare the total with the script type limit (see `suitescript-governance-guard`).
6. **Read results correctly.** `getValue({ name, join })` for the stored value (an internal id for a select field). `getText` for the display text. Pass `join` when the column has one. `result.id` is the record's internal id.
7. **Handle large work.** Past a few thousand rows, hand the id list to a Map/Reduce script (see `suitescript-mapreduce-builder`) instead of looping in one run.
8. **Check the filters.** Print `filters` and the first page in a sandbox. Confirm the count against the same search in the UI.

## Rules
- Oracle, Search Result Limits: "Search results are limited to 1,000 records" when you run SuiteScript searches with N/search, and a loaded saved search run with `Search.run()` can return up to 4,000 results through `each`. The `getRange` page adds that unlimited rows are supported at 1,000 per call. Treat 1,000 as the per-call ceiling and 4,000 as the `each` ceiling, and page for more.
- `ResultSet.each(callback)`: up to 4,000 results, 10 units, callback must return `true` to continue (`false` stops). Work inside the callback counts against script governance.
- `ResultSet.getRange({ start, end })`: `start` inclusive, `end` exclusive, at most 1,000 rows per call, 10 units a call. A range with no rows returns an empty array. A range past the end returns fewer rows than asked.
- `Search.runPaged({ pageSize })` returns `PagedData`, not rows. Read `count`, `pageRanges`, then `fetch({ index })` for each page (index starts at 0). `fetch` returns a `search.Page`, and the rows are in `page.data`.
- Search results are not cached. Records created, changed or deleted while you page can change the result set. Page over a stable filter (a date or status you control) when exactness matters.
- A filter value of the wrong type is ignored, and a server script logs an entry. A filter that "does nothing" is often a string where a number belongs.
- You cannot filter or add a column on a list/record field with its text. Use the internal id, or a formula with `name: 'formulatext'`.
- `contains` on Long Text and Rich Text fields matches only about the first 500 characters of the string you search for.
- Formula column names: `formulatext`, `formulanumeric`, `formuladatetime`, `formulapercent`, `formulacurrency`. The page says `formuladatetime`, not `formuladate`. Reference fields in the formula as `{fieldid}`. Formula text is evaluated by NetSuite, so test it in a saved search first.
- Joined filter: `name` is the field on the joined record, `join` is the field on the current record that holds the join (Oracle's example: `name: 'iscustom', join: 'role'` on an employee search).
- Text columns return at most about 4,000 bytes, fewer characters with multibyte text.
- `search.lookupFields({ type, id, columns })` costs 1 unit and reads body fields (joins allowed as `join.field`). A select field returns `{ value, text }`, a multiselect an array of them. Oracle's prose and sample disagree on whether a single select comes back as an object or a one-item array, so test in your account and code for both. Custom long text multiselect values are cut at 4,000 characters (1,300 with multiple languages enabled).
- `search.load` needs `type` only for standalone search types with no record type, such as system notes or deleted records.
- Do not add a null filter value: pass `isEmpty` / `isNotEmpty` operators instead.
- Client scripts: use the `.promise` variants where Oracle lists them. N/search does not work in unauthenticated client-side contexts.

## Output
1. The search code using `templates/paged-search.js`.
2. The call choice and why (row count, script type).
3. A units estimate: fixed cost plus pages times 5 plus per-row work.
4. A test plan: expected count from the UI, a sandbox run, the Execution Log lines to check.
5. Anything not verified.

## Example
Request: "Our nightly script loads a saved search and stops at 4,000 customers. We need all of them."

Answer shape: the script calls `each()`, which stops at 4,000. Switch to `search.load` plus `runPaged({ pageSize: 1000 })`, add an `internalid` ascending sort, and loop the page ranges with `fetch`. Cost is 5 for the load, 5 for `runPaged` and 5 per page: for 12,000 customers that is 5 + 5 + 12 x 5 = 70 units before per-row work. If each row then calls `record.load` (5 units on a customer) that adds 60,000 units, so move the per-row work to Map/Reduce and keep only the id list in the first stage.
