# Design notes: queue record, backoff, alerts, dashboard

## Queue record fields
Record id: `customrecord_example_int_queue` (replace the prefix part with your own).

| Field | Field id | Type | Notes |
|---|---|---|---|
| Integration | custrecord_example_iq_integration | Free-Form Text | Short code, for example `carrier_api`. Used to group and filter. |
| Operation | custrecord_example_iq_operation | Free-Form Text | For example `create_shipment`. |
| Source record | custrecord_example_iq_source | Free-Form Text | Record type and internal id, for example `itemfulfillment:123`. Text, so one field serves every record type. |
| Idempotency key | custrecord_example_iq_idemkey | Free-Form Text | Sent to the receiver on every attempt. Stable across retries. |
| Payload | custrecord_example_iq_payload | Long Text | The exact body to send. No secrets. At most 100,000 characters when written by SuiteScript. |
| Status | custrecord_example_iq_status | List/Record (Example Queue Status) | Pending, Retry, Done, Dead. |
| Attempts | custrecord_example_iq_attempts | Integer Number | Delivery attempts made so far. |
| Max attempts | custrecord_example_iq_maxattempts | Integer Number | Default 8. Per row, so one integration can differ. |
| Next retry | custrecord_example_iq_nextretry | Date/Time | Empty means due now. |
| Last attempt | custrecord_example_iq_lastattempt | Date/Time | |
| Last HTTP code | custrecord_example_iq_lastcode | Integer Number | 0 when no response was received. |
| Last error | custrecord_example_iq_lasterror | Text Area | Trimmed to 1,000 characters (the field holds 4,000 bytes). |

Optional: a Created From link per record type if you want a related-records subtab on the source
record. A text reference is simpler and enough for most queues.

Field limits (Oracle, "Field Type Descriptions for Custom Fields"): Free-Form Text 300 characters;
Text Area 4,000 bytes, which is 4,000 characters in English but fewer in other languages (up to 4
bytes per character); Long Text 1,000,000 characters in the UI and 100,000 through SuiteScript. The
templates trim the error text to 1,000 characters so a multi-byte response body cannot fail the
save. Reject or split a payload over 100,000 characters before enqueueing it.

## Status lifecycle
```
Pending --(call ok)--> Done
Pending --(retryable error, attempts < max)--> Retry (next retry = now + backoff)
Retry   --(call ok)--> Done
Retry   --(retryable error, attempts < max)--> Retry
any     --(non-retryable error or attempts >= max)--> Dead
Dead    --(admin sets Retry, attempts 0, next retry empty)--> Retry
```
Pending is a row that has never been tried by the processor. With inline-first enqueue the first
attempt already failed, so write it as Retry with attempts 1.

## Failure classification
| Outcome | Examples | Action |
|---|---|---|
| Success | HTTP 200, 201, 202, 204 | Done |
| Retry | Timeout, connection reset, DNS failure, HTTP 408, 425, 429, 500, 502, 503, 504 | Retry with backoff. For 429 honour a `Retry-After` header when present. |
| Retry, then Dead | HTTP 401, 403 | Credentials or permissions. Retry up to 3 attempts, then Dead and alert. |
| Dead at once | HTTP 400, 404, 409, 410, 422 | The request is wrong or the target is gone. |
| Dead at once | Error thrown while building the request | Bug or bad data in the row. |
| Unknown | 200 with an error body | Define it per integration. Treat the body, not the status, as the result. |

HTTP 409 may mean "already processed" on APIs with idempotency keys. Check the receiver's
documentation: if so, map it to Done.

## Backoff
`delay = min(cap, base * 2^(attempts - 1))`, then add or subtract up to 20 percent of jitter.

| Attempt that just failed | Delay with base 5 min, cap 6 h |
|---|---|
| 1 | 5 min |
| 2 | 10 min |
| 3 | 20 min |
| 4 | 40 min |
| 5 | 80 min |
| 6 | 160 min |
| 7 | 320 min |
| 8 | 360 min (cap), then Dead |

Total window before Dead is about 15 hours with these numbers. Match it to the receiver's usual
outage length: a partner with weekly maintenance needs a longer window than a service with an
SLA of minutes.

## Alert searches
Create each as a saved search on the queue record type (Lists, Search, Saved Searches, New, then
pick the custom record). The enabling steps for scheduled email are in Oracle's "Enabling Saved
Search Scheduled Email" topic.

1. **Dead letters.** Criteria: Status is Dead. Results: Integration, Operation, Source record,
   Attempts, Last HTTP code, Last error, Last attempt, link to the record. Email subtab: Send
   Emails According to Schedule on, Send if No Results off, recipients from a group.
2. **Stuck.** Criteria: Status is any of Pending, Retry, and Date Created before 24 hours ago (or
   Next retry before now minus an hour; use a formula or a relative date filter that your
   search type offers). Same email settings. Catches a processor that stopped running.
3. **Volume spike (optional).** Summary search grouped by Integration, count of rows created
   today, with a threshold in the Summary filter (Available Filters or criteria on the
   summary). Tells you a whole integration is failing even when each row is still retrying.

Notes from the Oracle topic: schedule times are the time the search runs and mail is sent; only
one scheduled saved search runs at a time per user, so stagger them; an inactive saved search
sends nothing. Verify the shortest schedule interval your account offers.

Scheduled search email is the alert path here. It is not instant: expect it at the schedule
interval, not at the moment of the failure. For an immediate message, send an email from the
processor's `summarize` stage with `N/email` when the Dead count for the run is above zero, and
rate limit it (one per run).

## Dashboard
Personalize Dashboard, drag Custom Search from Standard Content, Set Up, choose the saved
search. Oracle's page states a limit of six Custom Search portlets on the Home page; verify the
current number. Suggested set: Dead letters, Stuck, and a summary search of Integration by
Status. The searches must be available to the role: set the audience on each saved search.
A saved search can also be added as a custom reminder on the Reminders portlet.

## Retention
Done rows older than 30 days: delete or archive with a scheduled script, one row per
`record.delete`, and not in the same script that delivers. Keep Dead rows until a human
closes them. Mass deletion of production data stops for the user's yes (see `mass-delete-safely`).

## Things this design does not do
- It does not guarantee ordering. Two rows for the same record can be delivered out of order
  after a retry. If order matters, add a sequence field and hold later rows until earlier ones
  are Done, or key by record and process in a reduce stage.
- It does not make a non-idempotent receiver safe.
- It does not replace monitoring on the receiver's side.
