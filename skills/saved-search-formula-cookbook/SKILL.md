---
name: saved-search-formula-cookbook
description: Writes and fixes NetSuite saved search formulas. Gives 45 recipes, built from Oracle's documented functions and samples, for Formula (Text), Numeric, Date, Date/Time, Currency, Percent and HTML, explains the {field} and joined {record.field} syntax, CASE, NVL, DECODE, NULLIF, TO_CHAR, TO_DATE, ROUND and date arithmetic, aggregates in summary searches, Formula (HTML) and its risks, and the causes of "ERROR: Invalid Expression". Use when someone needs a formula column or criteria, a calculated date, an aging bucket, a safe division, a conditional sum, or a formula that errors.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Saved Search Formula Cookbook

A saved search formula runs inside Oracle SQL, with NetSuite field IDs in curly braces. The same text works as a Text formula and fails as a Date formula. A division works on every row until one quantity is zero. A CASE inside a Sum works, the same CASE mixed with a plain field in a summary search does not. This skill picks the formula type first, then a recipe, then checks the edges that cause "ERROR: Invalid Expression".

## When to use
- A saved search needs a calculated column, a calculated filter, a bucket, an age, a ratio or a conditional total.
- A formula returns "ERROR: Invalid Expression", "Field Not Found", "Invalid Formula" or a divide by zero error.
- HTML in a formula shows as plain text, or someone wants coloured or linked results.

Not for: slow searches (`saved-search-performance`), translating a search to SuiteQL (`suiteql-from-saved-search`), or SuiteScript search code (`n-search-patterns`).

## Workflow
1. **State the goal in one line:** the search type, whether the formula is a result column, a criteria row, a highlight condition or a custom formula field, the result type needed, and whether the search is detail or summary. Stop and ask if you cannot see the search type, because field IDs differ by record.
2. **Get real field IDs.** Use internal field IDs, not labels: Oracle warns that labels follow the user's language and can change results. Use the Formula popup Field dropdown or the Records Browser. For the internal ID of a List/Record field use `{field_name.ID}`. Joined fields use dot notation, `{record.field}`, and only records with search joins can be referenced.
3. **Pick the formula type by result.** Results can use Formula (Currency), (Date), (Date/Time), (HTML), (Numeric), (Percent), (Text). Criteria offer only (Date), (Numeric) and (Text). Choose by what the expression returns, because validation depends on the type. Text for character work and regular expressions, Numeric for arithmetic.
4. **Start from a recipe** in `references/recipes.md`. Change only the field IDs. Keep each formula under 1,000 characters: a longer one can preview and then fail on run.
5. **Handle empties.** Wrap divisors in `NULLIF(x,0)`, wrap nullable inputs in `NVL(x,0)` or `COALESCE(x,0)`. Compare checkboxes with `'T'` and `'F'`.
6. **Summary searches.** Put the row-level expression in the formula and set the Summary Type (Sum, Count, Maximum and so on), as Oracle's fiscal year example does with DECODE and Sum. If the formula contains an aggregate function itself, every function in it must be aggregate or listed in GROUP BY, never a mix.
7. **HTML only through Formula (HTML).** Follow `references/errors-and-html.md`: the feature, the permission, the content rules. Never put untrusted text into markup unescaped.
8. **Test small.** Work on a copy (Save As). Add a narrow date range. Check three rows by hand, one with empty inputs. Run it as a second role if the formula uses `{me}` or role tags. Never edit a shared or scheduled production search without asking the user.
9. **Check cost.** Oracle calculates formula values when the search runs, so a formula filter works row by row. Put native criteria first and use formulas for columns where possible, then see `saved-search-performance`.
10. **Report** the formula, its type, where it goes, and what you did not test.

## Rules
- Syntax: `{fieldid}` for the current record, `{record.field}` for a join, `{field.ID}` for the internal ID of a List/Record, `||` to join text, single quotes for strings.
- Variables Oracle documents: `{today}` (also `{now}`), `{me}` (also `{user}`, `{user.id}`), `{userrole}`, `{user.department}`, `{user.location}`, `{user.subsidiary}`, `{user.class}`, `{usercurrency}`.
- `{today}` is the current date in the user's time zone and date/time format. Date subtraction gives days. Use `TRUNC` on both sides if the time part gives fractions.
- Functions Oracle lists as supported include ABS, CEIL, FLOOR, MOD, ROUND, TRUNC, POWER, CONCAT, INITCAP, LOWER, UPPER, LPAD, RPAD, LTRIM, RTRIM, TRIM, REPLACE, SUBSTR, INSTR, REGEXP_SUBSTR, REGEXP_REPLACE, REGEXP_INSTR, TO_CHAR, TO_DATE, TO_NUMBER, ADD_MONTHS, LAST_DAY, MONTHS_BETWEEN, NEXT_DAY, COALESCE, NULLIF, NVL, NVL2, DECODE, CASE, RANK, DENSE_RANK, KEEP. Oracle says not every Oracle SQL expression is supported. LISTAGG is not on the list: verify in your account.
- Do not mix aggregate and non-aggregate functions in one formula.
- Analytic functions (`RANK() OVER`, `DENSE_RANK() OVER`) work in results columns only. Oracle SQL allows them only in the select list or ORDER BY, so a criteria formula that uses them errors.
- Encrypted fields (card numbers, national IDs) cannot be used in formulas and cause invalid expression errors.
- Formula (Text) results display as plain text only. Use Formula (HTML) for markup.
- Formula (Text) containing `<script>` tags does not display script output.
- Filtering on Quantity directly returns positive values only. Use a Formula (Numeric) with `{quantity}` to include negatives.
- Saved and advanced searches show 13 characters for Integer Number fields. Use a Formula (Text) for 14 digits or more.
- A custom formula field with Store Value cleared is not available in search results.
- Percent: Oracle's variance example multiplies by 100 and uses Formula (Percent) with ROUND.
- Use placeholders in shared files: `custbody_example`, `custrecord_example`.

## Output
1. The formula text, its type, and where to paste it (column, criteria, highlight, field).
2. The Summary Type to pair with it, if any.
3. A two-line explanation of each non-obvious part.
4. Edge cases covered (null, zero, negative, time zone) and ones not covered.
5. A test plan with three rows to compare.
6. A line for anything not verified, marked "verify in your account".

## Example
Request: "Invoice search: show how many days past due, and a bucket, and don't blow up when the due date is empty."

Answer shape: column 1, Formula (Numeric), `CASE WHEN {duedate} IS NOT NULL AND {duedate} < {today} THEN TRUNC({today}) - {duedate} ELSE 0 END`. Column 2, Formula (Text), the bucket CASE from the recipes (Current, 1 to 30, 31 to 60, 61 to 90, Over 90). Both guard the empty date, both use `{today}`, neither mixes types. Add the main line and status criteria natively, not in a formula. Test on a copy with a one-month date range, compare three invoices by hand, one with no due date. Mention that `{status}` text varies by language, so the status filter stays a native criterion.
