---
name: rest-suiteql-endpoint
description: Run SuiteQL through the NetSuite REST endpoint (POST /services/rest/query/v1/suiteql) from an external program: the required Prefer transient header, the q body, bound parameters, limit and offset paging, hasMore and totalResults, the 100,000 result ceiling, rate limits, and how it differs from N/query inside SuiteScript. Use when someone says "SuiteQL over REST", "Prefer: transient", "suiteql returns 1000 rows", "page through SuiteQL results", "SuiteQL offset limit", "REST query returns 400" or "export a table from NetSuite with Python".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteQL through REST

An external script that needs NetSuite data in rows, not records, should call the SuiteQL endpoint. It fails in a few
repeatable ways: the `Prefer: transient` header is missing, the paging loop stops after one page or runs past the
account ceiling, a 429 kills a long export, or the query is correct SuiteQL that REST rejects because the role lacks
permission on a table. This skill covers the request, the paging loop, and a stdlib Python template for it.

## When to use
- A program outside NetSuite (Python, a data pipeline, a test harness) must read rows with SQL.
- A paging loop returns too few rows, duplicates, or stops at 100,000.
- The endpoint returns 400, 401, 403 or 429.
- Deciding between this endpoint, `N/query` in a script, SuiteAnalytics Connect and a saved search.

Not for: writing the query itself (`suiteql-cookbook`), converting a saved search (`suiteql-from-saved-search`), writing
records (`suitetalk-rest-record-api`), auth setup (`netsuite-oauth2-m2m-setup`).

## Workflow
This endpoint reads data. It stops and asks the user before any step that touches a production account or sends real
credentials. Use a sandbox and a narrow query first.

1. **Confirm the account host.** `https://<accountid>.suitetalk.api.netsuite.com` (sandbox: `1234567-sb1`). Copy it from
   Setup > Company > Setup Tasks > Company Information, Company URLs subtab. Placeholder here: `tstdrv1234567`.
2. **Confirm access.** REST Web Services and SuiteAnalytics Workbook features on, role with REST Web Services (Full),
   Log in using Access Tokens (TBA) or Log in using OAuth 2.0 Access Tokens (OAuth 2.0), SuiteAnalytics Workbook
   (Edit), and view access to every record the query reads. Oracle's SuiteQL page lists no further permission. If a table returns nothing or an error for one role and works for another,
   compare role permissions first. (verify in your account)
3. **Write the query in Oracle SQL syntax**, not mixed with SQL-92, with named columns and a unique `ORDER BY`
   (for example `ORDER BY id`). Without a stable order, rows can repeat or go missing between pages.
4. **Send the request.**
   ```
   POST https://tstdrv1234567.suitetalk.api.netsuite.com/services/rest/query/v1/suiteql?limit=1000&offset=0
   Authorization: Bearer <access_token>
   Prefer: transient
   Content-Type: application/json

   { "q": "SELECT id, tranid FROM transaction WHERE type = ? ORDER BY id", "params": ["SalesOrd"] }
   ```
   `Prefer: transient` is required. The query goes in the JSON body under `q`. Values supplied by users go in `params`
   (anonymous `?` placeholders, one or more), never concatenated into `q`.
5. **Read the page.** The body has `items` (one object per row, columns as properties), `count`, `offset`,
   `totalResults` and `links`. Continue while `hasMore` is true. Keep `offset` a multiple of `limit`.
6. **Stop at the ceiling.** SuiteQL returns at most 100,000 results through REST. Past that, split the query by key
   range (`WHERE id > ?` with `ORDER BY id`, carrying the last id forward) or use SuiteAnalytics Connect with the
   NetSuite2.com data source.
7. **Retry only 429 and 5xx**, with exponential backoff and jitter, and a cap on attempts. A SuiteQL POST is a read,
   so retrying it is safe. A 400 never succeeds on retry.
8. **Run `templates/suiteql_paged.py`** for the loop. It takes the auth hook you supply, so no secret lives in the file.
   Test it offline: `python -m unittest discover -s tests`.
9. **Report** the row count, the pages fetched, and anything you could not verify.

## Rules
- Header `Prefer: transient` is required. Oracle's two pages describe the query parameter `q` as "in the body" and "after
  the query parameter"; the working form is a JSON body `{"q": "..."}`.
- Bound parameters (`params` array) are listed in Oracle's 2026.2 notes. If your account is on an earlier release, the
  body may reject `params`. Check the account's version, or fall back to validated literals. (verify in your account)
- Oracle's REST SuiteQL page states no maximum `limit`. The record API's default is 1000 per page and 1000 pages. Reports
  put the SuiteQL maximum at 1000 rows per request. The template starts at 1000 and shrinks to the size the server returns.
  (verify in your account)
- `hasMore` is documented for REST collection paging. Oracle's SuiteQL sample shows `count`, `offset`, `totalResults` and
  no `hasMore`. The template also stops when `offset + count >= totalResults`, so it works either way.
- Async execution is not supported by the REST query service. A long query holds a connection. Requests over 15 minutes
  time out. Narrow the query or use key-range slices.
- Concurrency is account wide and shared with other REST, SOAP and RESTlet traffic. Run one worker per export unless
  you have measured headroom in the Concurrency Monitor. A 429 body carries `CONCURRENCY_LIMIT_EXCEEDED`.
- Query results are not cached or snapshotted. If rows change while you page, you can see duplicates or gaps. For an
  exact export, filter on a fixed `lastmodifieddate` upper bound captured before the first call.
- Name casing of tables and aliases in results can vary and can change after a release. Read columns case-insensitively.
- Do not send `SELECT *` on wide tables. Name the columns. Large text columns cost more.
- Items carry column values only. Null columns may be absent from an item object, so use `row.get("col")`. (verify in
  your account)
- Do not mix SQL-92 and Oracle syntax, do not use square brackets, and do not sort on a long text column (only the
  first 250 characters compare).
- Never print the `Authorization` header, never log the full query when it contains user data, never commit tokens.

## Output
- The request (URL, headers, body with placeholders) for the first page.
- The paging rule used (limit, stop conditions, ceiling handling) and the retry rule.
- The template filled in for the user's query, with the auth hook left as a stub.
- A list of items marked "verify in your account".

## Example
Request: "Export all open sales orders to CSV from a nightly Python job."

Answer shape: Oracle SQL with named columns and `ORDER BY id`, status filter confirmed by the user, bound `params` if the
account supports them. Template configured with limit 1000. Expected volume under 100,000 rows, so plain paging works. If
it can exceed that, add the `id > ?` key-range loop. One worker, backoff on 429. Sandbox run first, compare the row count
with the same saved search. Not verified: the page size your account accepts above 1000.

See `references/suiteql-rest-vs-nquery.md` for the comparison with `N/query` and `references/sources.md` for the pages.
