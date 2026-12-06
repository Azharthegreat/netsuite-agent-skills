---
name: integration-outbound-sync-pattern
description: Design a NetSuite to external system push that survives bursts, outages and duplicates: afterSubmit with N/https versus queueing changes to a custom outbox record processed by a Map/Reduce script, idempotency keys, retries with backoff, ordering, avoiding loops when the external system writes back, and logging. Tool-agnostic. Use when someone says "push NetSuite changes to another system", "afterSubmit https.post", "duplicate sends", "integration lost an update", "retry failed webhook", "outbox pattern", "infinite loop between NetSuite and the other system" or "sync is slow when we import records".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Outbound sync pattern

A user event script that calls an external API on save works in a demo and breaks in production: a CSV import fires
thousands of calls, a slow receiver makes users wait on Save, a timeout loses the change or sends it twice, and the
receiver's write-back triggers the script again. This skill picks between a direct call and an outbox queue, then
gives the rules for keys, retries, order, loops and logs. It names no integration platform, and the receiver can be
anything that accepts HTTPS.

## When to use
- Changes to NetSuite records must reach another system within seconds or minutes.
- An existing `afterSubmit` call fails, duplicates, slows saves, or runs out of governance.
- Both systems write the same data and updates bounce between them.
- Designing the retry, ordering and monitoring story before building.

Not for: the HTTP call mechanics (`n-https-outbound-calls`), storing the API key (`suitescript-api-secrets`), building
the Map/Reduce itself (`suitescript-mapreduce-builder`), inbound calls into NetSuite (`restlet-api-designer`,
`suitetalk-rest-record-api`).

## Choose the pattern
| Question | Direct `afterSubmit` + `N/https` | Outbox record + Map/Reduce |
|---|---|---|
| Volume | A few records an hour, no imports | Bursts, CSV imports, mass updates, scheduled edits |
| Receiver | Fast, reliable, accepts duplicates | Slow, rate limited, or down at times |
| User impact | The user waits for the call on Save | None beyond one small record write |
| Failure | Change is lost unless you build a retry | Row stays pending, retried with backoff |
| Order and coalescing | None | Per record, latest state wins |
| Audit | Execution log only | One row per change with status, attempts, last error |
| Cost in NetSuite | `https` is 10 units a call, a user event has 1,000 units | One search and one save per change on the write path, calls happen in Map/Reduce |

Default to the outbox unless all of the left column holds. Never call out from `beforeSubmit`: a slow or failed call blocks
or aborts the save.

## Workflow
Anything that creates scripts, records or deployments in an account stops and asks the user first. Build in a sandbox.

1. **Write the contract.** Which record types, which events (create, edit, delete), which fields matter, what the receiver
   keys on (use one stable external key, for example `<recordType>:<internalId>`), whether the receiver upserts, whether it
   honours an idempotency header, and its rate limit and timeout.
2. **Decide the pattern** with the table above and say why in one sentence.
3. **Send state, not deltas.** The payload is the record's current tracked fields plus a version (its last modified
   timestamp). Then a replay, a duplicate and a late retry all converge on the same result.
4. **Design the outbox** (`references/outbox-record-design.md`): one open row per record, status, attempts, next attempt,
   last error, fingerprint of tracked fields, idempotency key.
5. **Write the enqueue user event** (`templates/outbox_enqueue_ue.js`). It never calls the receiver. It skips changes made
   by the integration user and changes that touch no tracked field, then creates or updates the one open row. It catches
   its own errors and logs them with the record id.
6. **Write the processor** (`templates/outbox_processor_mr.js`), scheduled every few minutes. `getInputData` reads due
   rows, `map` groups by record, `reduce` sends rows for one record in order, one call per row, then writes the outcome
   back. It checks each row's status before sending, so a restarted run does not resend a row already marked sent.
7. **Set retries.** Retry timeouts, 429 and 5xx with exponential backoff and jitter, honour `Retry-After`, cap attempts
   (the template uses 6), then mark the row failed. Do not retry other 4xx. No sleeping inside the script: store a next
   attempt time and let the next run pick it up.
8. **Close the loop risk** (see Rules). Use a dedicated integration user for inbound writes and skip that user in the
   enqueue script.
9. **Monitor.** A saved search of rows by status, a count of failed rows, the age of the oldest pending row, an alert when
   either passes a threshold. A reconciliation job that lists records modified after a watermark and absent from the
   outbox catches enqueue failures.
10. **Test in sandbox:** create, edit, double edit, delete, CSV import of 500 rows, receiver returning 500 then 200,
    receiver down for an hour, receiver timeout after accepting, a write-back from the receiver, a Map/Reduce restart
    mid-run. State which you ran.

## Rules
- Design for at least once delivery. Exactly once does not exist across HTTPS. Make the receiver and the payload
  idempotent: upsert by external key, and send an idempotency key such as `<recordType>:<id>:<version>` in a header if the
  receiver supports one.
- A timeout after the receiver accepted the request looks like a failure. A retry without an idempotency key or an
  upsert creates a duplicate.
- Coalesce: one open row per record. A second edit updates the row's fingerprint instead of adding another send.
- Order is guaranteed only inside one record: `map` emits the record as the key, and `reduce` receives all rows for that key.
  Map/Reduce does not order different keys. Do not design flows that need record B sent after record A unless the receiver
  accepts an orphan and fixes it when A arrives, or you accept one key and no parallelism.
- Processing must be restart safe. Oracle states that an interrupted Map/Reduce can run `map` or `reduce` again for
  pairs not yet marked complete, and a script should check for a restart to avoid duplicate processing. `retryCount`
  accepts 0 to 3, `exitOnError` defaults to false.
- Governance (Oracle): a user event has 1,000 units, a Map/Reduce `map` invocation 1,000, `reduce` 5,000,
  `getInputData` and `summarize` 10,000. `https` calls cost 10 units each, so one call per row keeps a reduce key cheap.
- Avoid loops: (1) give the external system its own NetSuite user and role and skip that user id in the enqueue script,
  (2) skip edits where no tracked field changed, (3) never write a marker field to the record from `afterSubmit`, which
  fires the script again, (4) let the receiver ignore a payload whose version it already holds, (5) when both systems
  can change the same field, define which one wins and compare versions.
- `afterSubmit` runs for every context: UI, CSV import, scripts, web services. `xedit` (inline edit, `submitFields`)
  delivers only the edited fields in `newRecord`, so treat it as "something changed" and read fresh state in the
  processor.
- Delete events have no record to read later. Store the external key on the row at enqueue time.
- Do not log payloads, headers or tokens. Log the outbox row id, record type and id, status code, attempt, elapsed time.
  Keep `lastError` short, never the response body of an auth call.
- Decide whether an enqueue failure should fail the user's save. The template logs and continues because the record is
  already written. Check in a sandbox what an error thrown in `afterSubmit` does in your account, and keep the
  reconciliation job either way. (verify in your account)
- Submitting the Map/Reduce from `afterSubmit` with `task.create` costs 20 units and fails if the deployment is already
  running. A scheduled deployment that polls the outbox avoids that.

## Output
- The pattern decision with its reason, and the contract (key, events, fields, receiver limits).
- The outbox record design and the status model.
- The enqueue and processor scripts adapted from the templates, with placeholders for ids and the API host.
- The retry table (which responses, delay, attempts) and the loop guards chosen.
- The monitoring searches and the test list with what ran and what did not.

## Example
Request: "When a sales order is approved we post it to our fulfilment system with `https.post` in afterSubmit. During
imports it times out, and sometimes the order arrives twice."

Answer shape: the import fires one call per order inside a 1,000 unit user event, and a timeout after the receiver accepted
the order triggers a second post. Move to the outbox: the user event writes one pending row per order, a scheduled
Map/Reduce sends them with an `Idempotency-Key` of `salesorder:<id>:<lastModified>`, retries 429 and 5xx with backoff and
marks the row sent or failed. The receiver upserts by order number. Integration writes come from a dedicated user and are
skipped. Tested in sandbox with 500 imported orders and a receiver that returns 500 once. Not verified: the receiver's
support for an idempotency header.
