---
name: suiteql-from-saved-search
description: Translate a NetSuite saved search (criteria, joined fields, formulas, summary types) into an equivalent SuiteQL query, with the record type to table mapping, join paths, BUILTIN.DF display values, BUILTIN.CONSOLIDATE, date handling and the mainline, taxline and iscogs flags on transactionline. Use when a user says "convert this saved search to SuiteQL", "rewrite this search as a query", "my saved search is too slow, can SuiteQL do it" or "what is the SuiteQL for this formula".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteQL from a saved search

People can build a saved search in minutes and then get stuck in SuiteQL: which table is "Transaction
search with item lines", where did the Main Line filter go, why does the result show twice as many rows,
and what replaces `{customer.email}` or `NVL({quantity},0)`. This skill walks a saved search definition
into SuiteQL piece by piece and proves the result against the search.

## When to use
- Moving a search into a Suitelet, Map/Reduce `getInputData`, a REST SuiteQL call or an integration.
- A saved search hits the 1,000 or 4,000 row ceilings or times out and a join-heavy query would be better.
- The user pastes search criteria and columns and asks for the equivalent SQL.

Not for: writing SuiteQL from a plain-language question (use `suiteql-cookbook`), or speeding up a
saved search without leaving it (use `saved-search-performance`).

## Workflow
1. Get the definition. You need: search record type, every criteria row (field, operator, value, the
   joined record if any, parentheses and And/Or if Use Expressions is on), every result column (field,
   join, summary type, function such as Month or Year, formula and its type, sort), and the summary
   criteria. If the user cannot paste it, ask them to read it from the Edit screen, or load the search in a
   script and log `search.load({id: 'customsearch_example'})` filters, `filterExpression` and columns.
   Stop and ask if criteria use fields you cannot map. Do not guess a field id.
2. Pick the base table from `references/record-type-mapping.md`. A Transaction search that shows item
   or line fields needs `transaction` joined to `transactionline`. A header-only search needs only
   `transaction`.
3. Map each criteria row with the operator table in `references/formula-equivalents.md`. Convert
   display names to internal ids and codes. Where the search says "Status anyof Pending Fulfillment",
   look up the status letters in the account first (see rule on statuses).
4. Apply the line flags (see Rules). Decide on purpose whether the result is one row per transaction
   (`mainline = 'T'` or no line join) or one per item line (`mainline = 'F'` and `taxline = 'F'`).
5. Map each result column. Plain fields become columns. Joined fields become joins on the id. Text
   display of a list field becomes `BUILTIN.DF(table.column)`. Use `LEFT JOIN` for joined result columns
   because joined result columns in a saved search behave like left joins and keep the row when the joined
   record is empty.
6. Map summary types: Group to `GROUP BY`, Sum, Count, Minimum, Maximum, Average to the same SQL
   functions, Count (Distinct) to `COUNT(DISTINCT x)`. Summary criteria go in `HAVING`.
7. Translate formulas with `references/formula-equivalents.md`. Replace `{field}` with a column,
   keep `NVL`, `NVL2`, `DECODE`, `COALESCE`, `NULLIF` and `CASE`. Anything depending on the logged-in user
   (`{me}`, `{userrole}`) becomes a bound parameter that the script supplies.
8. Handle dates and currency: see Rules. For multi-currency or consolidated amounts use the documented
   `BUILTIN.CONSOLIDATE` signature and say which amounts you could not verify.
9. Write the query, then give a column-by-column mapping table (search column, SQL expression, note).
10. Prove it. In sandbox or on a small date range, compare `SELECT COUNT(*)` and one `SUM` with the saved
    search, then diff the first 20 rows sorted the same way. Report any difference. Do not say the
    query is equivalent until the counts match. State the role you ran as, because both the search and
    the query only return what that role can see.

## Rules
- Line flags on `transactionline`: `mainline = 'T'` is the header-level row, `taxline = 'T'` is a tax
  entry, `iscogs = 'T'` is a cost of goods sold entry. Oracle's own SuiteQL example for an open sales
  order report filters `NVL(transactionLine.mainline, 'F') = 'F' AND NVL(transactionLine.taxline, 'F') = 'F'`
  and excludes item type `ShipItem`. Without these flags, a join returns the header row, tax rows and cost
  rows next to the item rows, which is why counts come out too high.
- Booleans in SuiteQL are the strings `'T'` and `'F'`, not true or false.
- Sales order line quantity is negated in Oracle's example (`transactionLine.quantity * -1`). Check the sign
  of `quantity` and `foreignamount` on one real order before you report totals.
- Status is a single letter for most transaction types, shared across types, so always filter `type` too
  (for example `type = 'SalesOrd'`). Sales order letters seen in a published example: B pending
  fulfillment, D partially fulfilled, E pending billing/partially fulfilled, F pending billing, G billed,
  H closed. Confirm in the account with
  `SELECT status, BUILTIN.DF(status) AS label, COUNT(*) FROM transaction WHERE type = 'SalesOrd' GROUP BY status, BUILTIN.DF(status)`.
- `BUILTIN.DF(field)` returns the display value without a join. Display text changes with the user's
  language, so filter on ids and codes and use `BUILTIN.DF` only in the SELECT list.
- Dates: use `TO_DATE('2026-01-31', 'YYYY-MM-DD')`, because SuiteQL has no date literals. Compare a
  `Datetime` column such as `createddate` with a `TO_DATE` value, not a plain string. To get the first day
  of the current month with documented functions use `LAST_DAY(ADD_MONTHS(CURRENT_DATE, -1)) + 1`.
- Relative ranges such as Last Fiscal Year are available as `BUILTIN.RELATIVE_RANGES('LFY', 'START')` and
  `BUILTIN.PERIOD(...)`. Look up other range ids on Oracle's `query.RelativeDateRange` page. Do not invent ids.
- `BUILTIN.CONSOLIDATE(amount, view, rateType, subsidiaryRateType, targetSubsidiary, period, book)` takes
  seven required arguments: view `'LEDGER'` or `'INCOME'`; consolidation rate `'DEFAULT'`, `'STANDARD'` or
  `'BUDGET'`; subsidiary rate `'DEFAULT'`, `'CURRENT'`, `'HISTORICAL'` or `'AVERAGE'`; target subsidiary id;
  period id; book `'DEFAULT'`. It needs a OneWorld account. Placeholders: subsidiary 1, period 396 (from
  Oracle's example), replace with real ids.
- `BUILTIN.CURRENCY_CONVERT(amount, targetCurrencyId, TO_DATE(...))` converts at the rate effective on the
  date given.
- Case: saved search text filters typically ignore case. SuiteQL string comparison may be case-sensitive (verify in your account), so
  compare `UPPER(col) = UPPER(?)`.
- Syntax limits from Oracle: no `WITH` clauses, no `LISTAGG`, no `DATEDIFF`, string concatenation uses
  `||` not `+`, no more than 1,000 values in one `IN` list, and do not mix ANSI and Oracle join syntax in
  one query. Oracle recommends Oracle SQL syntax over SQL-92 for performance, so if an ANSI query times
  out, try the comma-join form.
- `N/query` `runSuiteQL` returns at most 5,000 rows. Use `runSuiteQLPaged` beyond that (see
  `suiteql-cookbook`).
- Field availability differs by record. The Records Catalog in the account lists which fields exist
  for SuiteScript, SuiteAnalytics Workbook and REST. If a column errors, check it there.
- Custom fields: custom body and line fields keep their script ids
  (`custbody_example_flag`, `custcol_example_note`). List and record fields hold internal ids.
- A shortcut Oracle documents: a SuiteAnalytics Workbook or dataset loaded with `query.load('workbookid')`
  can be turned into SuiteQL with `toSuiteQL()`. The output is verbose but shows exactly how Oracle
  handles flags and joins. A saved search itself cannot be converted this way.

## Output
- The SuiteQL query, formatted, with bound parameters (`?`) for anything the user will change.
- A mapping table: each criteria row and column, the SQL used, and any assumption.
- A validation plan with the counts to compare, and a list of items marked "verify in your account".

## Example
Request: "Convert my saved search 'Open SO lines' to SuiteQL. Criteria: Type is Sales Order, Status any of
Pending Fulfillment and Partially Fulfilled, Main Line is false, Tax Line is false. Columns: Document
Number, Name, Item, Quantity, Formula (Numeric) `{quantity}-{quantityshiprecv}`."

```sql
SELECT
  t.tranid                                   AS document_number,
  BUILTIN.DF(t.entity)                       AS customer,
  BUILTIN.DF(tl.item)                        AS item,
  -1 * tl.quantity                           AS quantity,
  (-1 * tl.quantity) - NVL(tl.quantityshiprecv, 0) AS qty_open
FROM transaction t
  INNER JOIN transactionline tl ON tl.transaction = t.id
WHERE t.type = 'SalesOrd'
  AND t.status IN ('B', 'D')          -- confirm letters with the status query above
  AND NVL(tl.mainline, 'F') = 'F'
  AND NVL(tl.taxline, 'F') = 'F'
ORDER BY t.tranid
```
Notes returned with it: sign of quantity checked on one order, status letters confirmed, row count compared
with the search for the same statuses, and shipping lines still included unless the search excluded them.

## Files
- `references/record-type-mapping.md`: record types, tables, columns and join paths.
- `references/formula-equivalents.md`: operators, summary types, formula functions.
- `references/sources.md`.
