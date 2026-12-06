# Idempotency record

Create a custom record (Customization > Lists, Records, & Fields > Record Types > New):

| Item | Value |
|---|---|
| Record ID | `customrecord_example_idempotency` |
| Name field | the default Name is fine; the template does not set it |
| Field | `custrecord_example_idem_key`, Free-Form Text, stores `<VERB>:<client key>` |
| Field | `custrecord_example_idem_response`, Long Text, stores the JSON envelope returned the first time |

Permissions: the integration role needs Create and View on this record type.

Template behaviour:
1. `post` validates the body, builds `POST:<key>` and searches the record by that exact value.
2. If a row exists, the stored envelope is returned with `meta.replayed = true` and a new
   `requestId`. No second business record is created.
3. If not, the script does the work, then stores the envelope.

## Limits and honest caveats
- Lookup then insert is not atomic. Two calls with the same new key at the same moment can both
  miss. In practice this needs a client that retries within milliseconds of the first attempt.
  For anything that moves money or stock, make the target operation idempotent on its own
  (search by an external ID first, or store the client key on the business record).
- Store small responses only. Do not store whole record dumps.
- Decide a retention rule. Delete rows older than your clients' longest retry window (for example
  seven days) with a scheduled script. The delete job needs the user's approval before it runs in
  production.
- The saved response is returned as it was at first call, even if the record changed since.
- If the first attempt saved the business record but failed before saving the idempotency row,
  a retry creates a duplicate. Save the key row as soon after the business record as possible and
  prefer a business-key lookup for important data.
- Keys are scoped by verb here. If you add more `post`-style endpoints, scope the key by endpoint
  too, for example `POST:/items:<key>`.
- Clients: generate the key once per logical operation (a UUID), reuse it on every retry of that
  operation, never reuse it for a different operation.
