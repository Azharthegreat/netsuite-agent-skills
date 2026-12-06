# Saved search formula recipes

45 recipes. Function names and syntax come from Oracle's SQL Expressions page. Marked (Oracle) means the formula is Oracle's own sample, adapted only where noted. No recipe was run in a live account: field IDs below are common ones and differ by search type, so confirm each in the Formula popup Field dropdown or the Records Browser ("verify in your account"). Replace `custbody_example` and `custrecord_example` with your own IDs.

Type column: where the formula goes. Results columns accept Currency, Date, Date/Time, HTML, Numeric, Percent, Text. Criteria accept Date, Numeric, Text only.

## Text (Formula (Text))

| # | Goal | Formula | Notes |
|---|---|---|---|
| 1 | Quantity and item as one label | `{quantity} \|\| 'x ' \|\| {item}` | (Oracle). `\|\|` joins text. In a Markdown table the pipes are escaped: type `||` |
| 2 | Full name without double spaces | `TRIM(NVL({firstname},'') \|\| ' ' \|\| NVL({lastname},''))` | Individuals only. Company records have no first name |
| 3 | Proper case | `INITCAP({companyname})` | |
| 4 | Zero padded line number | `LPAD({line},3,'0')` | (Oracle) |
| 5 | Child part of "Parent : Child" | `REGEXP_SUBSTR({item},'[^:]+$')` | (Oracle). Leading space may remain: wrap in `TRIM()` |
| 6 | Parent part of "Parent : Child" | `REGEXP_REPLACE({item}, ':[^:]*$', '')` | Removes the last segment. Based on Oracle's REGEXP_REPLACE sample |
| 7 | Strip line breaks from a memo | `REPLACE({memo}, CHR(10), ' ')` | CHR is in Oracle's list |
| 8 | First 50 characters | `SUBSTR({memo},1,50)` | Position starts at 1 |
| 9 | Keyword flag, any case | `CASE WHEN INSTR(LOWER({memo}),'rush') > 0 THEN 'Yes' ELSE 'No' END` | INSTR is case sensitive, so lower first |
| 10 | Text with a fallback | `NVL({custbody_example_ref},'n/a')` | |
| 11 | Overdue label | `CASE WHEN {duedate} < {today} THEN 'Overdue' ELSE 'On Time' END` | Based on Oracle's sample, which uses CURRENT_DATE |
| 12 | Aging bucket | `CASE WHEN {duedate} >= TRUNC({today}) THEN 'Current' WHEN TRUNC({today}) - {duedate} <= 30 THEN '1-30' WHEN TRUNC({today}) - {duedate} <= 60 THEN '31-60' WHEN TRUNC({today}) - {duedate} <= 90 THEN '61-90' ELSE 'Over 90' END` | Branches run top to bottom. An empty due date falls to ELSE: add `WHEN {duedate} IS NULL THEN 'No date'` first |
| 13 | Day of week with date | `TO_CHAR({trandate},'DAY - DD Mon')` | Based on Oracle's day of week example on a custom record date |
| 14 | Sortable month label | `TO_CHAR({trandate},'YYYY-MM')` | |
| 15 | Quarter label | `TO_CHAR({trandate},'YYYY') \|\| '-Q' \|\| TO_CHAR({trandate},'Q')` | |
| 16 | Checkbox as words | `DECODE({isinactive},'T','Inactive','Active')` | Checkbox values compare as `'T'` and `'F'` |
| 17 | Internal ID of a List/Record field as text | `{entity.id}` | Format `{field_name.ID}` is Oracle's |
| 18 | Integer of 14 digits or more | `{custrecord_example_bignumber}` | Oracle: use Formula (Text), because searches show 13 characters for Integer Number |
| 19 | Running user's currency | `{usercurrency}` | Tag from Oracle's formula tag list. Results only |

## Numeric (Formula (Numeric))

| # | Goal | Formula | Notes |
|---|---|---|---|
| 20 | Days open | `{today}-{startdate}` | (Oracle). Criteria version: `({today}-{startdate}) > 3` |
| 21 | Whole days between two dates | `TRUNC({today}) - TRUNC({trandate})` | Removes the time part |
| 22 | Days overdue, never negative | `CASE WHEN {duedate} IS NOT NULL AND {duedate} < {today} THEN TRUNC({today}) - {duedate} ELSE 0 END` | |
| 23 | Safe division | `{amount}/NULLIF({quantity},0)` | (Oracle: use Y/NULLIF(X,0)) |
| 24 | Null as zero | `NVL({quantitycommitted},0)` | `COALESCE({quantitycommitted},0)` is the same (Oracle) |
| 25 | Round to cents | `ROUND({amount},2)` | |
| 26 | Boxes needed | `CEIL({quantity}/12)` | Replace 12 with your pack size |
| 27 | Remainder after full boxes | `MOD({quantity},12)` | |
| 28 | Absolute value | `ABS({amount})` | |
| 29 | Flip the sign | `{amount}*-1` | |
| 30 | Months since creation | `MONTHS_BETWEEN({today},{createddate})` | Fractional. Wrap in `TRUNC()` for whole months |
| 31 | Tenure in whole years | `TRUNC(MONTHS_BETWEEN({today},{hiredate})/12)` | Employee search |
| 32 | Hour of day | `TO_NUMBER(TO_CHAR({date},'hh24'))` | Oracle shows `TO_CHAR({date}, 'hh24')` |
| 33 | This month, as a filter | `CASE WHEN TRUNC({trandate},'MM') = TRUNC({today},'MM') THEN 1 ELSE 0 END` | Criteria, equals 1. A native date filter is cheaper |
| 34 | Rows belonging to me | `CASE WHEN {salesrep.id} = {me} THEN 1 ELSE 0 END` | Criteria, equals 1. `{me}` is the running user's ID. Oracle's formula tag page documents tags in results columns only: verify the tag works in criteria in your account |
| 35 | Rank of each row within its group | `DENSE_RANK() OVER (PARTITION BY {name} ORDER BY {trandate} DESC)` | Results column only. (Oracle shows the analytic form.) It cannot be a criteria filter: Oracle SQL runs analytic functions after WHERE, so they are allowed only in the select list or ORDER BY, and a criteria formula with OVER errors. To keep only the latest row per group, use a summary search (Maximum with When Ordered By Field) or SuiteQL. Check cost on large searches |

## Date and Date/Time

| # | Goal | Type | Formula | Notes |
|---|---|---|---|---|
| 36 | First day of month | Date | `TRUNC({trandate},'MM')` | Format argument is in Oracle's TRUNC (date) entry |
| 37 | Last day of month | Date | `LAST_DAY({trandate})` | |
| 38 | First day of next month | Date | `LAST_DAY({trandate})+1` | |
| 39 | Renewal date, 12 months on | Date | `ADD_MONTHS({trandate},12)` | |
| 40 | Next Saturday | Date | `NEXT_DAY({today},'SATURDAY')` | (Oracle) |
| 41 | Text to date | Date | `TO_DATE({custbody_example_datetext},'YYYY-MM-DD')` | A value that does not match the format makes the search error. Filter those rows out first |
| 42 | First non-empty date | Date | `NVL({custbody_example_ship_date},{trandate})` | |
| 43 | Time stamp of the run | Date/Time | `{now}` | (Oracle) |

## Currency and Percent

| # | Goal | Type | Formula | Notes |
|---|---|---|---|---|
| 44 | Line total | Currency | `{quantity}*{rate}` | Check that the search type has both fields |
| 45 | Percent variance between two values | Percent | `ROUND(({custrecord_example_value1} / NULLIF({custrecord_example_value2},0) - 1.00) * 100, 2)` | (Oracle: Formula (Percent), summary Group, function Round to Hundredths). NULLIF added |

## Conditional sums in summary searches

Pattern (Oracle): a row-level expression in a Formula (Numeric) column with Summary Type set to Sum.

| Goal | Formula | Summary Type |
|---|---|---|
| Count overdue rows per group | `CASE WHEN {duedate} < {today} THEN 1 ELSE 0 END` | Sum |
| Total of positive lines only | `CASE WHEN {amount} > 0 THEN {amount} ELSE 0 END` | Sum |
| Current year to date (calendar year) | `DECODE(TO_CHAR({trandate},'YYYY'),TO_CHAR({today},'YYYY'),{amount},0)` | Sum |
| Previous year to date (calendar year) | `DECODE(TO_CHAR({trandate},'YYYY'),TO_CHAR(ADD_MONTHS({today},-12),'YYYY'),{amount},0)` | Sum |
| Current fiscal year to date, year starts July | `DECODE(TO_CHAR(ADD_MONTHS({trandate},6),'YYYY'),TO_CHAR(ADD_MONTHS({today},6),'YYYY'),{amount},0)` | Sum |
| Previous fiscal year to date, year starts July | `DECODE(TO_CHAR(ADD_MONTHS({trandate},6),'YYYY'),TO_CHAR(ADD_MONTHS({today},-6),'YYYY'),{amount},0)` | Sum |

The four year to date formulas are Oracle's, from "Comparing Summed Amounts Across Two Fiscal Years for Transactions". Criteria in that example: check Use Expressions and enter on separate lines `Date is within this fiscal year to date` OR `Date is within last fiscal year to date`. `ADD_MONTHS` shifts the date to line up with the fiscal year, `TO_CHAR` takes the year, `DECODE` keeps the amount only when the years match.

Aggregates inside the formula: `SUM({amount})/NULLIF(SUM({quantity}),0)` is valid only if every function in the formula is an aggregate (Oracle). Which Summary Type to pair with it: verify in your account, community reports differ. A latest value per group, `MAX({amount}) KEEP (DENSE_RANK LAST ORDER BY {trandate})`, uses Oracle's KEEP qualifier: verify in your account.

## Joined fields

| Goal | Formula | Notes |
|---|---|---|
| Credit limit of the vendor joined to a contact | `{vendor.creditlimit}` | (Oracle) |
| Partner email on a customer search | `{partner.email}` | (Oracle: format `{fieldOnAppliedRecord.fieldOnJoinedRecord}`) |
| Joined fields from the dropdown | open the Formula popup, pick the join at the end of the Field list | Oracle: the system enters the correct ID |

Only records with search joins can be referenced. System notes joins (`{systemnotes.name}`) are expensive: Oracle advises avoiding system notes in searches.

## HTML (Formula (HTML))

Needs the Enable HTML Formulas in Search feature and the Create HTML Formulas in Search permission. See `errors-and-html.md`.

| Goal | Formula | Notes |
|---|---|---|
| Link to a customer record | `'<a href="/app/common/entity/entity.nl?id=' \|\| {entity.id} \|\| '" target="_blank">' \|\| {entity} \|\| '</a>'` | (Oracle) |
| Green or red approval text | `NVL2({approvalstatus}, '<span style="color:green;"> Approved</span>', '<span style="color:red;"> Not Approved</span>')` | (Oracle) |
| Overdue badge | `CASE WHEN {duedate} < {today} THEN '<span style="color:red;font-weight:bold;">Overdue</span>' ELSE 'OK' END` | Static markup only |
| Fixed link text | `'<a href="/app/common/entity/entity.nl?id=' \|\| {entity.id} \|\| '" target="_blank">Open customer</a>'` | Safest: no data inside the markup except an ID |

In a real formula type `||`. The backslashes above are only for the table.
