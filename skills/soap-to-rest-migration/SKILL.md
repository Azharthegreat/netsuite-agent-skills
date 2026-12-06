---
name: soap-to-rest-migration
description: Plan and carry out a move from NetSuite SuiteTalk SOAP web services to REST web services: Oracle's announced SOAP endpoint retirement timeline (2025.2 last endpoint, 2027.1 no new integrations, 2028.2 removal), a SOAP operation to REST operation map, the authentication change to OAuth 2.0 or TBA, what REST does not cover, and a migration checklist. Use when someone says "SOAP is being retired", "SOAP to REST", "WSDL 2025.2", "replace getList", "searchMoreWithId in REST", "SOAP integration stops working", "migrate SuiteTalk" or "is SOAP deprecated".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SOAP to REST migration

Oracle has set dates after which SOAP integrations stop working, and REST is not a one-to-one replacement. List
operations become batches, searches become SuiteQL or datasets, the login model changes, and a few SOAP features have
no REST twin. The usual failure is finding that out late. This skill gives the dates, the operation map, the gaps with
their alternatives, and an order of work.

## When to use
- An integration, connector or script uses a SOAP WSDL (`netsuite.wsdl`, `TokenPassport`, `getList`, `search`).
- Someone asks when SOAP ends, or whether a third-party connector will break.
- You must decide, per integration, between REST, SuiteQL, a RESTlet or leaving it for now.

Not for: the REST call details (`suitetalk-rest-record-api`), SuiteQL paging (`rest-suiteql-endpoint`), setting up
OAuth 2.0 (`netsuite-oauth2-m2m-setup`), TBA (`token-based-auth-setup`), your own RESTlets (`restlet-api-designer`).

## Timeline (Oracle)
| Release | What Oracle states |
|---|---|
| 2025.2 | The 2025.2 SOAP endpoint is the last planned endpoint. A later one ships only if a significant need arises. |
| 2026.1 | All newly built integrations should use REST web services with OAuth 2.0. |
| 2027.1 | No new integrations can be built with TBA, which SOAP requires. So no new SOAP integrations. One Oracle page adds that only the 2025.2 endpoint is supported from 2027.1. |
| 2027.2 | The SOAP Removal FAQ says only the last endpoint is supported and gets fixes. Older endpoints stay available, unsupported. |
| 2028.2 | All SOAP endpoints are disabled and SOAP integrations stop working. TBA support for existing integrations also ends (Oracle says "tentatively" 2028.2, SuiteAnalytics Connect excluded). |

With every release the oldest unsupported endpoint is switched off. Existing SOAP integrations keep working until then,
and their integration records can still be edited. The two Oracle pages differ on 2027.1 versus 2027.2 for the support
cutoff of older endpoints, so plan to the earlier date. Re-read the FAQ before quoting dates to a client: they are
announcements and can move. (verify in your account which release you are on and the current FAQ text)

## Workflow
Nothing in this skill writes to NetSuite until the user approves. Build and test in a sandbox. Each production cutover
is a separate approval.

1. **Inventory.** List every SOAP consumer: integration records (Setup > Integration > Manage Integrations), connectors
   and middleware flows, scripts holding a WSDL, partner SuiteApps. Find actual use from the Login Audit Trail and the
   web services usage log. (paths: verify in your account) For each, record: owner, operations called, record types,
   volume per day, schedule, and the current endpoint version.
2. **Classify each integration.** Third-party or partner SOAP app: ask the vendor for a REST or OAuth 2.0 version and a
   date. NetSuite-built SOAP app: Oracle says an alternative will be provided. Custom: continue below.
3. **Map every operation** with `references/operation-mapping.md`. Mark each as direct (REST verb), changed (batch,
   SuiteQL, dataset), or gap (RESTlet or drop).
4. **Check record coverage** for every record type in the metadata catalog and on Oracle's SOAP versus REST supported
   records page. Custom record, list, segment and transaction types use REST CRUD addressed by script id.
5. **Plan authentication.** SOAP needs TBA (the `TokenPassport`). REST accepts OAuth 2.0 (preferred) or TBA, but TBA cannot
   be used for new integrations from 2027.1. Create a new integration record for OAuth 2.0, with its own role and
   least-privilege permissions (`netsuite-oauth2-m2m-setup`). User-credential login (`changePassword`, `changeEmail`) has
   no REST equivalent.
6. **Plan throughput.** SOAP, REST and RESTlet requests share one account concurrency pool. A parallel run doubles the load
   for its duration. Replace `*List` calls with batch (100 per request, async) and size parallelism to the pool.
7. **Build the REST client** against a sandbox. Keep the business logic (what to sync) separate from the transport so
   both can be compared. Normalise payload differences (references as `{ "id": "..." }`, sublists as objects with an
   `items` array, enum values, dates). Check the shape in the metadata catalog, do not guess.
8. **Run both in parallel** in the sandbox on the same input. Compare record by record: created ids, field values,
   line counts, error behaviour on bad input.
9. **Cut over one integration at a time**, outside business hours, with a rollback plan (keep the SOAP path switchable
   until the next close). Ask the user to approve each production switch.
10. **Decommission.** Disable the old integration record and TBA tokens, remove WSDL files and secrets, update runbooks.
11. **Report**: dates, what moved, what is still SOAP and why, items marked "verify in your account".

## Rules
- Do not promise 100% parity. Oracle says some legacy SOAP functionality will not be exposed in REST.
- New work starts on REST with OAuth 2.0 now, not at 2027.1. TBA for REST and RESTlets is allowed for existing
  integrations, but Oracle recommends moving them to OAuth 2.0 too.
- REST has no list operations for some cases (for example `updateInviteeStatusList`): loop one by one.
- A REST list or filter call returns record ids and links, and conditions work on body fields only. If SOAP `search`
  returned columns or joined data, use SuiteQL (`rest-suiteql-endpoint`) or a dataset, not a REST record list.
- Legacy tax records are not supported in REST. Taxation through REST needs SuiteTax. Oracle advises SuiteTax even where
  legacy tax support is planned.
- Async: REST `Prefer: respond-async` jobs and SOAP asynchronous operations are different mechanisms. There is no
  `checkAsyncStatus` call, you poll `/services/rest/async/v1/job/<id>`.
- Use account-specific domains only. There is no `getDataCenterUrls` equivalent and none is needed.
- Where REST cannot do it, write a RESTlet (SuiteScript) rather than keep SOAP. A RESTlet has its own governance limit
  (5,000 units per request) and its own auth setup.
- Never put real account ids, tokens or WSDL credentials into the migration notes you hand back.

## Output
- The timeline table with the user's release noted.
- The inventory table (integration, owner, operations, volume, target approach, auth plan, date).
- The operation map filled for each integration, with gaps and chosen alternatives.
- The test and cutover plan, and the list of "verify in your account" items.

## Example
Request: "Our ERP connector calls getList, search and upsertList on SOAP. What do we do before 2028?"

Answer shape: `getList` becomes batch retrieve (`GET ...?expandRecords=true&ids=...`, async) or individual `GET`s.
`upsertList` becomes batch `PUT` upserts by `externalId`, 100 per request, sequential if parents precede children.
`search` is checked: if it returns whole records filtered by body fields, use REST `q`; if it uses joins or columns, move
to SuiteQL. Auth moves from TBA to OAuth 2.0 client credentials with a new integration record. Parallel-run in sandbox,
cut over in a quiet window. Not verified: which endpoint version the connector uses, and whether the vendor ships a REST
build.

See `references/operation-mapping.md`, `references/migration-checklist.md` and `references/sources.md`.
