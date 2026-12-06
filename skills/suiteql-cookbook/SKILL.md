---
name: suiteql-cookbook
description: Ready-to-run SuiteQL recipes for common NetSuite questions (open sales orders, AR aging, inventory on hand by location, items with no sales, transactions by date, employees and roles, custom records, script deployments), each with the feature or permission it needs, plus the real paging limits of N/query runSuiteQL (5,000 rows) and runSuiteQLPaged. Use when a user asks "give me a SuiteQL query for ...", "how do I get more than 5,000 rows", "SuiteQL for inventory by location" or "list all script deployments".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteQL cookbook

SuiteQL questions repeat: open orders, aging, stock by location, what has not sold, who has which role.
The tables and flags are easy to get subtly wrong (tax lines in your totals, a status letter that means
something else on purchase orders, a 5,000 row cut-off nobody noticed). This skill gives checked recipes,
says what each needs, and shows how to page past the limits.

## When to use
- The user wants a SuiteQL query for a business question and has not built it yet.
- A query returns "only 5,000 rows" or must run over more data than one call returns.
- You need a starting query to adapt, with its assumptions listed.

Not for: converting an existing saved search (use `suiteql-from-saved-search`), or tuning a slow saved
search (use `saved-search-performance`).

## Workflow
1. Restate the question in record terms: which records, which date field, which status, which currency,
   header or line level. If it is ambiguous (for example "open orders"), ask which statuses count. Stop and
   ask rather than guess.
2. Find the nearest recipe in the index below. Open `references/recipes.md` and read only that recipe
   and the header notes.
3. Confirm prerequisites from the recipe's "Needs" line: the feature (Multi-Location Inventory, OneWorld,
   Multiple Currencies, Support), the role's view access to every record queried, and whether the query
   runs through a script, REST or a tool.
4. Adapt the recipe. Keep bound parameters (`?`) for anything the user supplies. Never build SQL by
   concatenating user input. Name columns, do not use `SELECT *`.
5. Fix statuses and codes by looking them up in the account (recipes 3 and 4) before hard-coding letters.
6. Decide the call type from the expected row count. Under 5,000 rows: `query.runSuiteQL`. More: use
   `query.runSuiteQLPaged` with a unique `ORDER BY` (template in `templates/suiteql_paged.js`). Over REST,
   loop on `hasMore`.
7. Run it read-only in sandbox with a narrow date range first. Compare one count or total with the
   matching standard report or saved search. Say which checks you ran and which you could not.
8. Hand back the query, the parameters, the assumptions, and the checks.

## Rules
- SuiteQL here only reads. Do not use it, or any script around it, to change data.
- `runSuiteQL` returns at most 5,000 results (Oracle). `runSuiteQLPaged`: page size 5 to 1,000, default
  50, at most 1,000 pages, at most 100,000 rows in total unless SuiteAnalytics Connect is enabled.
  REST SuiteQL returns at most 100,000 results.
- Paged queries need a sort order, ideally unique. Without it pages can repeat or skip rows.
- Dates need `TO_DATE('2026-01-31', 'YYYY-MM-DD')`. There are no date literals.
- Booleans are `'T'` and `'F'`. Test flags with `NVL(col, 'F') = 'F'` when they can be NULL.
- Always filter transaction queries by `type`. Status letters are shared across types.
- Transaction line queries must decide on `mainline`, `taxline` and `iscogs`, or totals include header,
  tax and cost rows.
- `BUILTIN.DF` is for display. Filter on ids and codes.
- Never concatenate more than 1,000 ids into one `IN` list.
- A role only sees what its permissions allow, so the same query can return different rows for different
  users. Say which role you assumed.
- Avoid `SELECT *`, `OR` chains and many joins (Oracle's SuiteQL best practices), and system notes
  without a date filter (Oracle's search guidance).
- Mixing ANSI and Oracle join syntax in one query is invalid. Oracle recommends the Oracle syntax.
- Recipes were assembled from Oracle's documentation and published examples. They were not run against a
  live account by the author. Treat each "verify" note as a required check.

## Recipe index (`references/recipes.md`)
Sales and receivables
1 open sales orders by customer, 2 sales order lines still to ship, 3 status letters for a transaction
type, 4 transaction types in the account, 5 transactions created in the last N days, 6 by transaction
date range, 7 incremental load since a timestamp, 8 count by month and type, 9 AR aging summary, 10 open
invoices for one customer, 11 top customers by invoiced amount, 12 customers with no recent invoice,
13 customers with sales rep and terms, 14 duplicate customer emails.

Items and inventory
15 inventory on hand by location, 16 below reorder point, 17 items with no sales in N days, 18 items
created or changed recently, 19 item lookup by name prefix.

Purchasing and payables
20 open purchase orders by vendor, 21 unpaid vendor bills.

Finance
22 open posting periods, 23 chart of accounts, 24 posting lines for one account, 25 consolidated amount
with `BUILTIN.CONSOLIDATE`.

People and access
26 active employees with supervisor, 27 roles per employee, 28 permissions of one role.

Scripts and customisation
29 script deployments, 30 custom record types, 31 rows of a custom record, 32 system notes for a record,
33 recently modified files, 34 open support cases.

Patterns
35 bound parameters, 36 long `IN` lists, 37 incremental export without gaps, 38 count first then page.

## Output
- The query in a code block with a one-line purpose, the parameters and their types.
- A "Needs" line (features, role access, call type).
- The assumptions (statuses, currency, book, flags) and the validation you did or still need to do.

## Example
Request: "Inventory on hand by location, only items with stock."

Answer: recipe 15. Needs the Multi-Location Inventory feature and Item view access, reads
`inventoryitemlocations` joined to `item`, filters `quantityonhand <> 0`. Under 5,000 rows, so
`runSuiteQL` is fine. If the account has a few hundred thousand item-location rows, use the paged template
with `ORDER BY BUILTIN.DF(il.location), i.itemid, i.id`. Verify the `quantityavailable` column in your
account, because a forum thread reports errors on it in some multi-location setups.

## Files
- `references/recipes.md`: the 38 recipes and patterns.
- `references/paging-and-limits.md`: `runSuiteQL`, `runSuiteQLPaged`, REST and Map/Reduce limits.
- `templates/suiteql_paged.js`: SuiteScript 2.1 helper that returns all rows page by page.
- `references/sources.md`.
