# Limits, gaps and what to verify

## Record coverage
- Oracle publishes "REST Web Services Supported Records" (by category: Communication, Entity, File Cabinet, HCM, List,
  ERP, Marketing, SuiteBilling, Pricing, Website) and "SOAP Web Services and REST Web Services Supported Records" (a side
  by side table). Anything not listed is not supported. The lists change by release (2026.1 added records such as
  Accounting Book, Tax Schedule, Win/Loss Reason), so read the live page.
- At the time this skill was written, Oracle's comparison table marked these as SOAP only (verify, the list moves):
  Note, Group, Lead, Project, Prospect, Inventory Detail, Order Type, Payment Method, Note Type, Solution, Support
  Case Issue, Support Issue Type, Item Demand Plan, Landed Cost, Time, Email Template, Commerce Category, Budget,
  Budget Import. Oracle's 2026.1 notes say Win/Loss Reason, Accounting Book and Tax Schedule became fully supported in
  REST, which shows how fast the table moves. Several records are REST only (for example Subscription Plan,
  Price Book, Inventory Count). For leads and prospects, check how the `customer` record exposes stage in your account.
- Custom fields, custom lists, custom records, custom segments and custom transactions support CRUD. The metadata
  catalog is personalised per user, so a role without access to a custom record will not see it.
- File cabinet records follow their own article ("Working with File Cabinet Records in REST Web Services").
- Matrix items and payment instruments (General Token, Payment Card, Payment Card Token) are covered for supported types.

## Behaviour limits (Oracle, "Limitations of REST Web Services")
- Query results return record ids and links only, with non-expanded references. Query conditions use body fields only.
- Translations: custom records follow the user's language preference, standard records use the company primary language.
  The translation sublist cannot be read or updated.
- Records always load in edit mode, even for `GET`.
- Custom sublists are not available.
- `\n` and `\r` must be escaped as `\\n` and `\\r` to be saved.
- No asynchronous execution in the query service.

## Throughput
- Concurrency: account level, shared by SOAP web services and RESTlets, plus REST. The limit depends on service tier and
  SuiteCloud Plus licences. Oracle's worked example sums a base value and a per-licence amount, and the numbers differ
  between Oracle's pages and third-party summaries, so read your own account's figure in the Concurrency Monitor
  (Oracle's "Monitoring Web Services and RESTlet Concurrency").
- A request that runs longer than 15 minutes times out.
- Batch: 100 records per request, asynchronous, sequential by default.
- Collection paging: 1000 per page, 1000 pages, 100,000 results without SuiteAnalytics Connect.
- Request size: reported as 104 MB by a third-party summary. Not confirmed on an Oracle page. (verify in your account)

## Open questions this skill does not answer
- Exact success codes of `DELETE`, upsert and attach (Oracle's pages read here do not state them).
- Whether every record type accepts `PUT` upsert. Oracle says only that most do and the rest return an error.
- How a sublist is replaced as a whole with `PATCH` (REST API Browser).
- Retention of async job results.
- Whether the `fields` parameter combines with `expandSubResources` on your record type.
