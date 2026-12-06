# Envelope and error table

## Success

```json
{
  "ok": true,
  "status": 201,
  "data": { "id": 123 },
  "meta": { "requestId": "<uuid>", "remainingUsage": 4780, "replayed": false }
}
```

## Failure

```json
{
  "ok": false,
  "status": 422,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request failed validation.",
    "details": [ { "field": "quantity", "issue": "below 0" } ]
  },
  "meta": { "requestId": "<uuid>", "remainingUsage": 4790 }
}
```

`status` mirrors the HTTP code you would use on a normal API. The real HTTP status is still 200
for anything your code catches, so clients read `ok` first.

## Status and code table used by the template

| status | code | When | Client should |
|---|---|---|---|
| 200 | none | Read, update, delete done | Use `data` |
| 201 | none | Created | Store `data.id` |
| 400 | `BAD_REQUEST` | Body not an object, bad id, bad parameter | Fix the request, do not retry |
| 400 | `BAD_IDEMPOTENCY_KEY` | Key missing or malformed | Fix the request |
| 403 | `FORBIDDEN` | `INSUFFICIENT_PERMISSION` from NetSuite | Fix the role, do not retry |
| 404 | `NOT_FOUND` | `RCRD_DSNT_EXIST` | Do not retry |
| 422 | `VALIDATION_ERROR`, `INVALID_FIELD_VALUE` | Input fails rules or NetSuite rejects a value | Fix the data |
| 429 | `RATE_LIMITED` | `SSS_REQUEST_LIMIT_EXCEEDED` surfaced inside the script | Retry with backoff and jitter |
| 500 | `INTERNAL_ERROR` | Anything unmapped | Retry only idempotent calls, then report the requestId |
| 503 | `BUDGET_LOW` | Not enough usage units left to write safely | Retry later, send smaller batches |

Concurrency rejections from the platform itself come back before your code runs, so the client
must also treat the platform error `SSS_REQUEST_LIMIT_EXCEEDED` as retryable even though it will
not have your envelope. The Oracle docs describe it as an HTTP 400 with that error code; handle it
by code, not by status alone.

## Platform errors outside your envelope (from Oracle's RESTlet error handling page)

| HTTP | Meaning |
|---|---|
| 302 | Wrong NetSuite data center. Build the RESTlet domain dynamically |
| 400 | Unhandled runtime error in the script |
| 401 | No valid login session (also bad token) |
| 403 | Request sent to an invalid domain |
| 404 | No RESTlet at that URL (check script and deploy IDs, deployment Released) |
| 405 | Method without an entry point |
| 415 | Unsupported or missing Content-Type |
| 500 | Server problem you cannot fix by resending. Contact support |
| 503 | Database offline or connection unavailable |

Error body format follows the request Content-Type. For `application/json`:
`{"error":{"code":"...","message":"..."}}`.

Platform error codes worth knowing: `INVALID_LOGIN_ATTEMPT` (problem in the auth header),
`INVALID_REQUEST` (malformed OAuth header), `INVALID_RETURN_DATA_FORMAT` (response does not match
the Content-Type), `SSS_INVALID_SCRIPTLET_ID` (script or deployment ID wrong or deployment
disabled), `TWO_FA_REQD` (role requires two-factor authentication).

## Designing codes
- Codes are upper snake case, stable, documented. Messages are for humans and may change.
- One code per cause the client can act on differently. Do not mint a code per field.
- `details` is for machine-readable specifics (the field list), never for stack traces.
