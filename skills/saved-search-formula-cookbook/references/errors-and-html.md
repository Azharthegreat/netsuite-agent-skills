# Formula errors and HTML in formulas

## Errors

| Message | Likely causes | What to do | Basis |
|---|---|---|---|
| ERROR: Invalid Expression | The formula is longer than 1,000 characters (it can preview, then fail when the search runs) | Shorten, split across columns, or move logic to a custom formula field | Oracle |
| | Aggregate and non-aggregate functions in one formula | Make every function aggregate, or list the non-aggregate ones in GROUP BY. Or move the row-level logic inside the aggregate | Oracle |
| | An encrypted field (card number, national ID) is referenced | Remove it. SQL cannot decrypt it | Oracle |
| | A function or syntax that NetSuite does not support | Check the function on the SQL Expressions list. Oracle says not every Oracle expression works | Oracle |
| | A label used instead of the internal field ID, or a field ID that does not exist on this search type | Use the Field dropdown in the Formula popup. Use `{field.ID}` for List/Record IDs | Oracle (IDs and language) |
| | A joined field from a record that has no search join | Use a record with a search join | Oracle |
| | The formula type does not match the result (for example Formula (Date) for a number) | Change the formula type to match what the expression returns | Oracle community SuiteTip, not an Oracle Help Center page |
| | `TO_DATE` or `TO_NUMBER` on a value that does not match the format | Filter bad rows out with a native criterion, or test with `REGEXP_INSTR` first | Common behaviour: verify in your account |
| ERROR: Field Not Found | A custom field or search formula is not recognised for this user or role | Check the role's access in the field's Default Level for Search/Reporting and the permissions table on its Access subtab | Oracle (Creating Formula Fields) |
| ERROR: Invalid Formula | A syntax or data type error in a custom formula field | Fix the formula on the field's Validation and Defaulting subtab | Oracle |
| Possible divide by zero | A divisor that is zero on some row | Use `Y/NULLIF(X,0)`. Apply NULLIF to every divisor | Oracle. Community reports show complex formulas sometimes need it on each divisor |
| HTML shows as text | The formula is Formula (Text), which displays plain text only | Use Formula (HTML) | Oracle |
| Formula (HTML) column gone after editing | The editor lacks the Create HTML Formulas in Search permission | Give the role the permission, or use Save As on a copy | Oracle |
| `<script>` output missing | Script tags in Formula (Text) do not display output | Do not use script tags | Oracle |
| Formula field missing from results | The custom formula field has Store Value cleared | Check Store Value on the field. For a non-stored formula, Oracle points to a SuiteAnswers article (ID 1017388) | Oracle |
| Quantity filter drops returns | Filtering on Quantity returns positive values only | Use a Formula (Numeric) with `{quantity}` | Oracle |
| Long integer shows truncated | Searches show 13 characters for Integer Number | Use a Formula (Text) | Oracle |

## Triage order

1. Copy the search (Save As). Never debug in the original.
2. Confirm the formula type matches the result.
3. Replace the formula with one field, `{amount}`. If that works, add pieces back one at a time.
4. Count the characters.
5. Check for aggregate functions and the Summary Type on the column.
6. Check every field ID in the Records Browser or the Field dropdown.
7. Check for NULL inputs and zero divisors.
8. Run it as the role that will use it.

## HTML in formulas

What Oracle documents:

- Formula (Text) results display as plain text only, for search security. Replace Formula (Text) fields that contain HTML with Formula (HTML).
- Enable the feature at Setup > Company > Enable Features, Analytics subtab, Enable HTML Formulas in Search.
- Users need the Create HTML Formulas in Search permission to create searches with HTML formulas. It was initially granted to roles with Create level on SuiteScript and Full level on Perform Search. Others get it on the role's Permissions subtab, Setup subtab.
- A user without the permission who edits a search with Formula (HTML) columns has those columns removed, and can only save a copy with Save As.
- Searches that still hold HTML in Formula (Text) are listed at Lists > Search > Saved Searches with HTML in Formula(Text).
- Do not use `<script>` tags. Results containing them do not display script output, to prevent cross-site scripting.
- Oracle says HTML escaping is applied as needed to results returned by formulas.

Risks to check before shipping an HTML formula:

1. **Data inside markup.** Memos, names, item descriptions and other typed text can contain markup. Prefer static markup plus an internal ID. If a field must appear in HTML, treat it as untrusted. Do not put it inside an attribute, a style or an event handler.
2. **Links.** Build record links from an internal ID with a fixed path. Never build a link from free text.
3. **Who can create them.** Give the permission only to roles that need it. Anyone who can edit a search with HTML can change what other users see in it.
4. **Audience.** Review shared and public searches that have HTML columns. Do not put sensitive data in a public search.
5. **Exports and email.** Community posts report that Formula (HTML) shows as plain text in exports and that it may return nothing in an Order By. These are user reports: verify in your account before relying on HTML in scheduled emails or exports.
6. **Highlighting versus HTML.** If only the row colour matters, use the Highlighting subtab, which needs no HTML.
