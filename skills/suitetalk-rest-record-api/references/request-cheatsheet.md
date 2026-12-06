# Request cheatsheet

Replace `tstdrv1234567` with your account host. Every request needs an `Authorization` header from your OAuth 2.0
or TBA setup. Placeholders only: `<access_token>`.

## Base URLs
```
https://tstdrv1234567.suitetalk.api.netsuite.com/services/rest/record/v1/<recordType>[/<id>|/eid:<externalId>]
https://tstdrv1234567.suitetalk.api.netsuite.com/services/rest/record/v1/metadata-catalog[/<recordType>]
https://tstdrv1234567.suitetalk.api.netsuite.com/services/rest/query/v1/suiteql
https://tstdrv1234567.suitetalk.api.netsuite.com/services/rest/async/v1/job/<jobId>
```
`record` and `query` are services, `metadata-catalog`, `dataset` and `suiteql` are sub-services. Oracle's URL schema page
does not describe the `async` service, the job path comes from the async pages.

## Create
```
POST /services/rest/record/v1/customer
Authorization: Bearer <access_token>
Content-Type: application/json

{ "companyName": "Example Co", "subsidiary": { "id": "1" }, "externalId": "CID001" }
```
Reply: `204`, no body, `Location: https://.../record/v1/customer/647`. The new internal id is `647`.

## Read
```
GET /services/rest/record/v1/customer/107?fields=companyName,email,entityId
GET /services/rest/record/v1/salesOrder/1?expandSubResources=true
GET /services/rest/record/v1/salesOrder/1/item
GET /services/rest/record/v1/salesOrder/1/item/1
GET /services/rest/record/v1/customer/eid:CID001
```
Reply `200`, `Content-Type: application/vnd.oracle.resource+json; type=singular`, with a `links` array (HATEOAS). The
`fields` parameter selects body fields only, not sublist or subrecord fields. As of 2021.1 enum fields return both the
internal id and the label by default; `simpleEnumFormat=true` returns only the id (reported by Oracle's community
notice, verify in your account).

URL forms for sub-resources (Oracle):

| Subresource | Pattern |
|---|---|
| Select field's record | `{parent}/{id}/{selectField}` |
| Sublist | `{parent}/{id}/{sublist}` |
| Sublist line | `{parent}/{id}/{sublist}/{lineId}` |
| Subrecord | `{parent}/{id}/{subrecord}` |
| Sublist of a subrecord | `{parent}/{id}/{subrecord}/{sublist}/{lineId}` |
| Subrecord of a line | `{parent}/{id}/{sublist}/{lineId}/{subrecord}/{sublist2}/{lineId2}` |

A sub-resource cannot be created or deleted on its own. It is created inside its parent and removed with it (often a
subrecord can be set to `null`).

## List and filter
```
GET /services/rest/record/v1/customer?limit=2
GET /services/rest/record/v1/customer?limit=2&offset=2
GET /services/rest/record/v1/purchaseOrder/?q=externalId IS "RED|PO|1337"
```
Response: `links` (`next`, `prev`, `first`, `last`, `self`), `items` (each `{ "links": [...], "id": "107" }`), `count`,
`offset`, `hasMore`, `totalResults`. `offset` must be divisible by `limit` (`offset=20, limit=10` is valid). Defaults are
1000 results per page on at most 1000 pages. Without SuiteAnalytics Connect the ceiling is 100,000 results. Oracle's
own examples contain typos in the `next` and `last` links, so follow your live `links` rather than building URLs from
the sample. Query conditions work on body fields only.

## Update
```
PATCH /services/rest/record/v1/customer/107
Content-Type: application/json

{ "companyName": "Updated Name" }
```
Reply `204` with `Location`. A body field set to `null` is deleted. To delete only the fields you name:
```
PATCH /services/rest/record/v1/customer/107?replaceSelectedFields=true&replace=comments
{ "comments": null }
```
How to replace a whole sublist (the `replace` parameter naming the sublist) is documented in the REST API Browser. Do
not guess it. (verify in your account)

## Upsert
```
PUT /services/rest/record/v1/customer/eid:CID002
Content-Type: application/json

{ "firstName": "Jane", "lastName": "Example", "isPerson": true, "subsidiary": { "id": "1" } }
```
Creates when no record has that external id, updates when one does. Do not pass an internal id in the body. Oracle's
page does not list the response codes or the record types that support it. A type without external id support fails
with an `INVALID_RCRD_TYPE` style error (reported, verify).

## Batch (asynchronous only)
```
POST /services/rest/record/v1/salesOrder
Prefer: respond-async
Content-type: application/vnd.oracle.resource+json; type=collection
X-NetSuite-idempotency-key: <uuid>

{ "items": [ { "externalId": "SO-1", "memo": "one" }, { "externalId": "SO-2", "memo": "two" } ] }
```
- Up to 100 records per request. Operations: add (`POST`/`PUT`), update (`PATCH`/`PUT`), upsert (`PUT`), retrieve
  (`GET ...?expandRecords=true&ids=1,2,eid:X`), delete (`DELETE ...?ids=1,2`).
- Runs sequentially in request order by default. For independent items add `Prefer: batch-processing="parallel"`.
  Use sequential when children reference a parent's external id, and for inventory adjustments, transfers and builds.
- In an update item, `id` or `externalId` identifies the record. If both are present, `id` wins.
- The reply is 202 with a `Location` job path. A single reply does not carry all results.

## Poll an async job
```
GET /services/rest/async/v1/job/123456                    -> { "completed": false, "progress": "pending", ... }
GET /services/rest/async/v1/job/123456/task               -> list of tasks, each with a "request" link
GET /services/rest/async/v1/job/123456/task/2             -> { "completed": true, "progress": "succeeded", ... }
GET /services/rest/async/v1/job/123456/task/2/result      -> that task's result
```
Use `completed` as the finish signal. Oracle shows only `pending` and `succeeded` as `progress` values, so treat any
other value as a failure until proven otherwise. The pages do not state how long jobs and results are kept: read
results soon after completion. Use the `Location` value from your own 202, not the sample ids.

Async is not supported by the REST query service (SuiteQL).

## Error body
```json
{
  "type": "https://www.w3.org/Protocols/rfc2616/rfc2616-sec10.html",
  "title": "Bad Request",
  "status": 400,
  "o:errorDetails": [
    { "detail": "Error while accessing resource: You have entered an Invalid Field Value 9999 for the following field: item",
      "o:errorCode": "INVALID_CONTENT", "o:errorPath": "item.items[0].item" }
  ]
}
```
Optional detail fields: `o:errorPath` (JSON path in the body), `o:urlPath`, `o:errorHeader`, `o:errorQueryParam`.

| `o:errorCode` | HTTP | Meaning | Client action |
|---|---|---|---|
| `INVALID_LOGIN` | 401 | Token invalid | Check the Login Audit Trail, fix auth |
| `INVALID_CONTENT` | 400 | A body value is invalid | Fix the field named by `o:errorPath` |
| `INVALID_REQUEST` | 400 | Malformed request (for example a stray space in a query parameter) | Fix the request |
| `NONEXISTENT_ID` | 404 | Record does not exist | Do not retry |
| `CONCURRENCY_LIMIT_EXCEEDED` | 429 | Account concurrency limit hit | Back off with jitter, retry |
| `IDEMPOTENCY_ERROR` | 400 | Same idempotency key already submitted | Poll the job in `Location` |
| `UNEXPECTED_ERROR` | 500 | System error with an error id | Report the error id to support |

Oracle's 429 example puts a top-level `o:errorCode: USER_ERROR` beside the detail code. Read the detail entry.
