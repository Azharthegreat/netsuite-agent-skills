---
name: suitetalk-rest-record-api
description: Build and debug calls to the NetSuite SuiteTalk REST web services record API (/services/rest/record/v1): base URL with account id, create, read, update, delete, sublists and sub-resources, fields and expandSubResources, upsert by external id (eid:), batch and async requests (Prefer respond-async), o:errorDetails error bodies, the metadata catalog and concurrency limits. Use when someone says "REST record API", "PATCH a customer", "eid: upsert", "expandSubResources", "REST web services 204 no body", "o:errorCode", "CONCURRENCY_LIMIT_EXCEEDED" or "which records does REST support".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteTalk REST record API

REST web services look like plain CRUD until the first surprise: a create returns no body, a list returns only ids,
sublists come back as links, an upsert fails on a record type that has no external id, and a burst of calls dies with
a 429 that belongs to the whole account. This skill gives the request shapes that Oracle documents, the places where
the pages disagree with each other, and the order to check things in.

## When to use
- Creating, reading, updating, deleting or upserting NetSuite records from an external program over HTTPS.
- A REST call returns 400, 401, 404 or 429 with an `o:errorDetails` body.
- A response has links where you expected sublist lines, or a list has ids only.
- Moving many records at once (batch) or running a slow request asynchronously.
- Checking whether a record type, field or sublist is available in REST.

Not for: running SuiteQL (use `rest-suiteql-endpoint`), authentication setup (use `netsuite-oauth2-m2m-setup` or
`token-based-auth-setup`), SOAP migration (use `soap-to-rest-migration`), your own endpoints (use `restlet-api-designer`).

## Workflow
Anything that writes to NetSuite (POST, PUT, PATCH, DELETE, batch, attach, transform) stops and asks the user first. Run
it against a sandbox before production and show the request body before sending.

1. **Get the host.** `https://<accountid>.suitetalk.api.netsuite.com/services/rest/record/v1/<recordType>`. Copy the
   service URL from Setup > Company > Setup Tasks > Company Information, Company URLs subtab, and make it a
   configuration value. Sandbox ids become lowercase with a hyphen (`1234567-sb1`). Placeholder used here:
   `tstdrv1234567`.
2. **Check the prerequisites.** REST Web Services feature on (Setup > Company > Enable Features, SuiteCloud subtab,
   SuiteTalk (Web Services) section, SuiteCloud terms accepted), plus SuiteAnalytics Workbook (Analytics subtab). The
   role needs REST Web Services (Full), Log in using Access Tokens (Full) for TBA or Log in using OAuth 2.0 Access
   Tokens for OAuth 2.0 (the two are different permissions), and SuiteAnalytics Workbook (Edit). Oracle advises against the Administrator role for
   integrations. Authentication: OAuth 2.0 for new work, TBA only for existing integrations (see the two auth skills).
3. **Look up the record before writing code.** `GET .../record/v1/metadata-catalog/?select=customer,salesOrder` lists
   fields, sublists and enum values for the calling user, custom fields included. Use the REST API Browser or the
   supported-records page for coverage. Do not assume a SOAP record exists in REST (see `references/limits-and-gaps.md`).
4. **Pick the operation** from the table below. Send `Content-Type: application/json`.
5. **Read the response by status, not by body.** Create and update return 204 with no body and a `Location` header;
   take the new internal id from the last path segment. Do not parse an empty body.
6. **For lists, page.** `?limit=&offset=`; read `hasMore`, `totalResults`. Items hold `id` and `links` only, so fetch
   each record, or use SuiteQL when you need columns (`rest-suiteql-endpoint`).
7. **For many writes, batch.** Up to 100 records per request, `Prefer: respond-async`, then poll the job and read each
   task result (`references/request-cheatsheet.md`).
8. **Handle errors by `o:errorCode`.** Retry only 429 `CONCURRENCY_LIMIT_EXCEEDED` (with backoff) and, carefully, 5xx.
   A 400 or 404 fails the same way every time.
9. **Test and report.** Say which calls you ran in the sandbox and which you did not.

## Operations
| Goal | Request | Success | Notes |
|---|---|---|---|
| Create | `POST .../record/v1/customer` | 204, `Location` header | Body needs the mandatory fields. Reference fields are objects: `{"id": "1"}`. |
| Read one | `GET .../customer/107` | 200 | `?fields=companyName,email` limits body fields. Sublist fields cannot be selected. |
| Read with lines | `GET .../salesOrder/1?expandSubResources=true` | 200 | Without it, sublists and subrecords are links. |
| Read a line | `GET .../salesOrder/1/item/1` | 200 | Sublist as `.../item`. Subrecords by name. |
| List | `GET .../customer?limit=100&offset=0` | 200 | Default 1000 per page, at most 1000 pages. Offset must be divisible by limit. |
| Filter | `GET .../customer?q=email IS "a@example.com"` | 200 | Body fields only. Result is ids and links. |
| Update | `PATCH .../customer/107` | 204, `Location` | Omitted fields stay. A body field set to `null` is deleted. `replaceSelectedFields=true&replace=<field>` limits deletion to the named fields. |
| Upsert | `PUT .../customer/eid:CID001` | verify | Creates or updates. Only with `PUT` and `eid:` in the URL. |
| Delete | `DELETE .../customer/107` | verify | Sub-resources are removed with the parent, never directly. |
| Attach | `POST .../customer/660/!attach/contact/106` | verify | Contacts and files only. Detach with `!detach`. |
| Metadata | `GET .../metadata-catalog/?select=customer` | 200 | Also `application/swagger+json` and `application/schema+json` links. |

## Rules
- A record is addressed by type plus internal id, or by `eid:<externalId>` anywhere an id is accepted. External ids use
  letters, digits, `_` and `-`. A `|` in an external id breaks URL parsing: filter with
  `?q=externalId IS "RED|PO|1"` instead. Set it on create with the body field `externalId`.
- Upsert works only on record types that support external ids and only with `PUT`. If both an internal and an external
  id are sent in a batch item, the internal id wins.
- REST loads every record in edit mode, even for `GET`. A non-administrator who reads an administrator's employee
  record gets the "only an administrator is allowed to edit" error.
- Custom sublists are not available in REST. Translation sublists cannot be read or written. Custom records, lists,
  segments and transactions support CRUD, addressed by script id (`customrecord_example`).
- Legacy tax is not supported. Taxation through REST needs SuiteTax.
- To save a `\n` or `\r` inside a string, escape it as `\\n` and `\\r`.
- Unknown field names in a body produce a warning by default (`X-NetSuite-PropertyNameValidation: warning`). Send
  `error` while developing so typos fail loudly. `X-NetSuite-PropertyValueValidation` defaults to `error`.
- Async: add `Prefer: respond-async`. The reply is 202 with `Preference-Applied: respond-async` and a `Location` of
  `/services/rest/async/v1/job/<id>`. Add `X-NetSuite-idempotency-key: <uuid>` so a repeated submit returns
  `IDEMPOTENCY_ERROR` and the original job link instead of a second job.
- Concurrency is governed at account level and shared with SOAP and RESTlet traffic. A request running over 15 minutes
  times out. Over the limit returns 429. Watch usage in the Concurrency Monitor, and cap your client's parallel calls.
- Do not read optimistic locking into the API. The pages used here describe no ETag or `If-Match` behaviour. Re-read
  before a conflicting update, or design for last write wins. (verify in your account)
- Never put credentials in the request examples you hand back. Use `<access_token>` style placeholders.

## Output
- The exact requests (method, URL, headers, body) with placeholders, in the order to run them.
- The expected status and where the result lives (`Location`, job id, body).
- The error codes to expect and which one the client retries.
- A list of items marked "verify in your account".

## Example
Request: "Sync customers from our ERP. Create if new, update if it exists, 5,000 a night."

Answer shape: store the ERP key as `externalId`. Use `PUT .../customer/eid:<erpKey>` per record for low volume, or
batch upserts (100 per request, `PUT` on the collection with `externalId` on each item, `Prefer: respond-async`,
idempotency key per batch) for 5,000 rows. Poll the job, read each task result, log failures with `o:errorPath`. Retry
only 429 with backoff and keep parallel batches under the account concurrency limit. Run 50 records in sandbox first.
Not verified: whether your customer type accepts upsert on every subsidiary field you send.
