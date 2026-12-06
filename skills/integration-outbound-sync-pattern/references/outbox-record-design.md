# Outbox record design

Custom record `customrecord_example_outbox` (placeholder ids). Create it in a sandbox, then deploy with SDF or by the
user in the UI after approval (`custom-record-designer`).

| Field id | Type | Purpose |
|---|---|---|
| `custrecord_example_ob_rectype` | Free-form text | Record type id of the source record (`salesorder`, `customrecord_example`) |
| `custrecord_example_ob_recid` | Integer | Internal id of the source record |
| `custrecord_example_ob_event` | Free-form text | `create`, `edit`, `xedit` or `delete`. Informational, the payload is current state |
| `custrecord_example_ob_status` | Free-form text | `pending`, `retry`, `sent`, `failed` |
| `custrecord_example_ob_fingerprint` | Long text | JSON of the tracked field values at enqueue time. Used to skip no-op edits |
| `custrecord_example_ob_attempts` | Integer | Sends tried so far |
| `custrecord_example_ob_next_min` | Integer | Earliest next attempt as whole minutes since the epoch (`Math.floor(Date.now() / 60000)`) |
| `custrecord_example_ob_key` | Free-form text | Idempotency key used on the last send |
| `custrecord_example_ob_extkey` | Free-form text | External key sent to the receiver, stored at enqueue so a delete can still be sent |
| `custrecord_example_ob_lasterr` | Free-form text (300 chars) | Short last error: HTTP status or error name, no bodies, no headers |

Minutes since the epoch fit comfortably in an integer field and give minute-level backoff, which a date-only filter cannot.

## Status model
```
(create/edit) -> pending -> sent
                   |
                   +--> retry (next attempt later) -> sent
                   |                              \-> retry ... -> failed (attempts used up)
                   +--> failed (permanent response, for example 400 or 422)
```
- One open row (`pending` or `retry`) per record. A new change updates it and sets it back to `pending` with the next
  attempt time of now. Attempts are kept so a flapping record still reaches `failed`.
- `sent` rows are history. Delete or archive them on a schedule, for example after 30 days, so the record type stays small.
- `failed` rows need a human. Requeue by setting status `pending` and attempts `0`.

## Uniqueness
NetSuite does not give a custom record a unique constraint on two fields. Two near-simultaneous saves of the same
source record can create two open rows. That is tolerated: the processor sends current state each time and the receiver
upserts, so the second send is a no-op. If you must prevent it, add a lookup in the enqueue script and accept the race, or
use the external id field of the outbox row as a lock key (verify how your account handles a duplicate external id).

## Searches to save
- Open rows by age: status is `pending` or `retry`, sorted by internal id ascending. Alert when the oldest is over a threshold.
- Failed rows: status `failed`, with source record link columns.
- Throughput: count of `sent` rows per day.
- Reconciliation: source records with last modified after the watermark that have no `sent` or open row after that time.

## Backoff table used by the template
| Attempt (after failure) | Delay before next try |
|---|---|
| 1 | 4 minutes, plus up to 20 percent jitter |
| 2 | 8 minutes |
| 3 | 16 minutes |
| 4 | 32 minutes |
| 5 | 64 minutes |
| 6 | status `failed` |

A `Retry-After` header on a 429 or 503 overrides the table when it asks for longer.

## Ordering notes
- Per record: `map` emits the record key, `reduce` receives all open rows for that key and sends them lowest internal id
  first, stopping at the first retryable failure.
- Across records: no order. Receivers should accept child before parent, or the sender should include the parent's
  external key and let the receiver create a placeholder.
- Strict global order: one deployment, one key for every row, concurrency 1. Throughput falls to one reduce at a time.
  Use it only when a business rule demands it.
