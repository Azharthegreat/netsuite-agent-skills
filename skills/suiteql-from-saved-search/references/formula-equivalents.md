# Saved search to SuiteQL: operators, summaries and formulas

## Criteria operators (N/search operator names)

| Saved search operator | SuiteQL | Note |
|---|---|---|
| is | `col = ?` | Text: `UPPER(col) = UPPER(?)` for case-insensitive match |
| is not | `col <> ?` | Also keeps NULL out. Add `OR col IS NULL` if the search kept blanks |
| any of | `col IN (?, ?, ?)` | Max 1,000 values per `IN` list (Oracle). Lists use internal ids |
| none of | `col NOT IN (...)` | NULL rows are dropped by `NOT IN`. Add `OR col IS NULL` to match the search |
| contains | `UPPER(col) LIKE '%' \|\| UPPER(?) \|\| '%'` | Oracle's search help calls contains the costliest mechanism |
| starts with | `UPPER(col) LIKE UPPER(?) \|\| '%'` | |
| does not contain | `UPPER(col) NOT LIKE ...` | |
| is empty / is not empty | `col IS NULL` / `col IS NOT NULL` | Empty text can be NULL, test with a small query |
| greater than, less than, and so on | `>`, `<`, `>=`, `<=` | |
| between | `col BETWEEN ? AND ?` | |
| on / on or after / on or before | `=`, `>=`, `<=` with `TO_DATE(..., 'YYYY-MM-DD')` | |
| within (relative range) | `BETWEEN` two `BUILTIN.RELATIVE_RANGES(id, 'START')` and `'END'` | Look up the range id on Oracle's `query.RelativeDateRange` page |
| checkbox is true / false | `col = 'T'` / `col = 'F'` | Use `NVL(col, 'F') = 'F'` for flags that can be NULL |
| And / Or with parentheses (Use Expressions) | the same parentheses | Oracle resolves parentheses from the inside out. Keep them explicit |
| Not (row-level) | wrap the group with `NOT ( ... )` | |

Oracle says to avoid `OR` predicates where possible and run a separate query for each.

## Summary types

| Search summary | SQL |
|---|---|
| Group | `GROUP BY` the expression |
| Sum, Minimum, Maximum, Average | `SUM`, `MIN`, `MAX`, `AVG` |
| Count | `COUNT(col)` or `COUNT(*)` |
| Count (Distinct) | `COUNT(DISTINCT col)` |
| Summary criteria | `HAVING` |
| Sort | `ORDER BY`, add `DESC`, `NULLS LAST` as needed |
| Show first N rows | `SELECT TOP N` (Oracle's example) |

Every non-aggregate column in the SELECT list must be in `GROUP BY`. A display value `BUILTIN.DF(x)`
goes in both places, as in Tim Dietrich's AR aging query.

## Date functions
Supported per Oracle's function list: `ADD_MONTHS`, `LAST_DAY`, `MONTHS_BETWEEN`, `NEXT_DAY`,
`CURRENT_DATE`, `CURRENT_TIMESTAMP`, `TO_DATE`, `TO_TIMESTAMP`. Tim Dietrich's published queries also use
`SYSDATE` and `TRUNC(SYSDATE)`. Not supported: `DATEDIFF`.
- Days between: `CURRENT_DATE - t.duedate` (date minus date gives days in Oracle SQL).
- First day of this month: `LAST_DAY(ADD_MONTHS(CURRENT_DATE, -1)) + 1`.
- First day of last month: `LAST_DAY(ADD_MONTHS(CURRENT_DATE, -2)) + 1`.
- Month label: `TO_CHAR(t.trandate, 'YYYY-MM')`. Oracle's function page lists `TO_CHAR` for numbers only, but
  published queries use it on dates. Verify in your account.
- `{today}` in a formula is the current date in the user's time zone. `CURRENT_DATE` in SuiteQL may
  differ by time zone, so compare on a late-evening test.

## Formula translation

| Saved search formula | SuiteQL |
|---|---|
| `{trandate}` | `t.trandate` |
| `{entity}` (display name) | `BUILTIN.DF(t.entity)` |
| `{entity.id}` | `t.entity` |
| `{customer.email}` (joined) | `c.email` after `LEFT JOIN customer c ON c.id = t.entity` |
| `{item.displayname}` | `i.displayname` after joining `item` |
| `NVL({quantity}, 0)` | `NVL(tl.quantity, 0)` |
| `CASE WHEN {status} = 'Billed' THEN 1 ELSE 0 END` | Compare the letter or `BUILTIN.DF(t.status) = 'Sales Order : Billed'` |
| `DECODE`, `NVL2`, `COALESCE`, `NULLIF` | same names (listed by Oracle) |
| `{today} - {duedate}` | `CURRENT_DATE - t.duedate` |
| `Y / NULLIF(X, 0)` | same, Oracle's own divide-by-zero advice |
| `REGEXP_LIKE` | not listed. Use `REGEXP_INSTR(col, pattern) > 0` |
| `LISTAGG` | not supported. Return rows and join in the script |
| `{me}`, `{user.id}`, `{userrole}` | no SuiteQL equivalent. Pass as `?` from `runtime.getCurrentUser()` |
| `{usersubsidiary}` | same, pass as a parameter |
| Formula (HTML) | render in the script, SuiteQL returns data only |
| Window or analytic `SUM() OVER` | Oracle lists `SUM` as usable as an aggregate or analytic function, alongside `ROW_NUMBER`, `RANK`, `DENSE_RANK`. The `OVER` syntax is not shown, so confirm it in your account |
| Concatenation `+` | `\|\|` |

Formula tips from Oracle: no mixing aggregate and non-aggregate functions in one formula, and use internal
field ids because display values change with the user's language.

## Amount columns
- Transaction currency amounts: `transactionline.foreignamount`, `transaction.foreigntotal`.
- Posting amounts per accounting book: `transactionaccountingline.amount`, `debit`, `credit`. Filter
  `accountingbook` on multi-book accounts.
- Convert with `BUILTIN.CURRENCY_CONVERT` or `BUILTIN.CONSOLIDATE`. Compare one total with the standard
  report before trusting it.
