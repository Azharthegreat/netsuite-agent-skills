# Search call comparison

All figures from Oracle's NetSuite Help Center (see `sources.md`).

| Need | Call | Units | Row limit | Notes |
|---|---|---|---|---|
| One record, a few body fields | `search.lookupFields` | 1 | one record | Joins as `join.field`. Select returns `{ value, text }`. |
| Up to 1,000 known rows | `Search.run().getRange({ start, end })` | 10 per call | 1,000 per call | `end` is exclusive. Empty array when no rows. |
| Loop with early stop | `ResultSet.each(cb)` | 10 | 4,000 results | `cb` returns true to continue. Silent stop at the limit. |
| Large or unknown size | `Search.runPaged({ pageSize })` then `fetch` | 5, plus 5 per page | pageSize 5 to 1000, at most 1000 pages | Needs a unique sort. `count` gives the total. |
| Load saved search | `search.load` | 5 | n/a | Then `run`, `runPaged` or `getRange`. |
| Build search | `search.create`, `createFilter`, `createColumn` | none | n/a | Wrong-type filter values are ignored. |

## Choosing

- Reading one or two fields from a record you already know: `lookupFields` (1 unit) beats `record.load` (5 to 10 units).
- Many fields from many rows: add the columns to the search. Do not load each record.
- More than a few thousand rows to process: page the ids, then process in Map/Reduce.
- Updating after reading: `record.submitFields` costs 10 / 2 / 5 for transaction / custom / other records against 30 / 6 / 15 for a load-and-save (`record.load` 10 / 2 / 5 plus `Record.save` 20 / 4 / 10), but check whether the record type supports it.

## Governance worked example

12,000 customers, `pageSize: 1000`:

- `search.load`: 5
- `runPaged`: 5
- 12 `fetch` calls: 60
- Fixed total: 70 units, before any work per row.

The riptutorial formula for paged cost (5 plus 5 per page) is a third-party source. The Oracle governance table lists the same 5-unit figures for `runPaged` and `fetch`.

## Filter and column gotchas

- Wrong type for a filter value (a string where a number belongs): value ignored, log entry on server scripts.
- List/record fields: pass internal ids, or use `formulatext` to compare text.
- `contains` on Long Text or Rich Text: about 500 characters of the search string.
- Column sort cannot change after the column object is created.
- Formula types: `formulatext`, `formulanumeric`, `formuladatetime`, `formulapercent`, `formulacurrency`.
- Operators: use `search.Operator` members (ANYOF, NONEOF, IS, ISNOT, CONTAINS, STARTSWITH, ISEMPTY, ISNOTEMPTY, ONORAFTER, WITHIN and others listed on Oracle's enum page).
