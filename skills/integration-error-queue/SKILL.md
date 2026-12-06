---
name: integration-error-queue
description: Design an error and retry queue inside NetSuite for outbound integration calls, so a failed API call is stored, retried with backoff, dead-lettered after the limit, and surfaced by email and dashboard. Use when someone says "integration failed and we lost the order", "retry failed API calls", "dead letter queue in NetSuite", "error queue custom record", "retry with backoff", "failed webhook calls", or "how do I monitor an integration in NetSuite".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Integration error and retry queue

An integration script calls an external API, the API times out or returns 503, the script logs an
error and moves on. Nothing retries it, nobody is told, and a week later someone asks why order
SO-1234 never reached the warehouse. The Execution Log is not a queue: it is hard to search, it is
not retried from, and entries age out. This skill builds a small queue as a custom record, a
processor that retries with growing delays, a dead-letter state for rows that need a human, and
the alert and dashboard on top.

## When to use
- An outbound call (HTTPS, SFTP hand-off, webhook) must not be lost when the far side is down.
- You need to see which calls failed, why, how many times, and what is waiting.
- You are replacing "log it and hope" with something an admin can monitor and re-drive.

Not for inbound traffic (RESTlets receiving calls): the sender owns the retry there. For the
call itself see `n-https-outbound-calls`; for secrets see `suitescript-api-secrets`.

## Workflow
Anything that deploys, saves records in production or schedules a script stops for the user's yes.
Build in a sandbox first.

1. **Pin the contract.** Which integration, which operation, what makes a call safe to repeat
   (an idempotency key the far side honours), and what the far side does on a duplicate. If the
   receiver cannot dedupe, retries can double-post: say so and stop for a decision.
2. **Design the record.** Use `templates/customrecord_example_int_queue.xml` and the field table in
   `references/design-notes.md`: integration, operation, source record reference, idempotency
   key, payload, status, attempts, max attempts, next retry, last attempt, last error, last HTTP
   code. Status is a custom list: Pending, Retry, Done, Dead.
3. **Classify failures** before writing code (table in `references/design-notes.md`).
   Retry: timeouts, network errors, HTTP 429 and 5xx. Dead at once: HTTP 400, 404, 409, 422
   (the payload or mapping is wrong, repeating it will not help). 401 and 403: retry a few times
   then dead, because an expired credential is fixed by a human, not by waiting.
4. **Enqueue, do not call twice.** The integration script writes a row on first failure with
   `templates/lib_enqueue_failed_call.js`. Decide whether the first attempt happens inline (and
   only failures are queued) or every call is queued and the processor sends. Inline-first has
   lower latency; queue-first gives one code path and one place to throttle.
5. **Build the processor** from `templates/mr_integration_retry_processor.js`: Map/Reduce, one row per
   map call, search for due rows, one delivery attempt per row, then update the row. Set the
   endpoint script parameter, wire `deliver()` and `classify()`, set the status list ids.
6. **Schedule it.** One deployment, repeating. A short interval means a retry can start a few
   minutes after `next retry`, which is fine. Choose the shortest interval the Schedule subtab
   offers that you actually need (verify in your account). Keep one deployment: two deployments
   of the same script can pick the same rows.
7. **Alert.** Saved search on the queue record, results where Status is Dead, plus a second
   search for "Pending or Retry and older than N hours" (stuck). On each, Email subtab: enable
   Send Emails According to Schedule, add recipients, turn Send if No Results off so a quiet day is
   silent. Details in `references/design-notes.md`.
8. **Dashboard.** Add each search to the Home dashboard with the Custom Search portlet (Personalize
   Dashboard, Standard Content). A summary search grouped by Integration and Status gives counts.
9. **Re-drive path.** Document how an admin retries a Dead row: set Status to Retry, attempts to
   0, next retry empty. Never edit the payload without a system note saying why.
10. **Test in the sandbox** against a stub endpoint that returns 200, 503, 429, 422 and a
    timeout. Check: attempts increment, next retry grows, 422 goes Dead at once, the max-attempt
    row goes Dead, the alert email arrives, the Done row is not picked up again. Report PASS,
    FAIL or Not verified for each.

## Rules
- Store the payload as it was sent, not a reference to a record that may have changed. Replays
  must send the same bytes unless a human decides otherwise.
- Do not put secrets in the payload field. Anyone who can view the record can read it. Mask
  personal data you do not need to replay.
- Long Text custom fields hold 1,000,000 characters in the UI but only 100,000 when written by
  SuiteScript, and Text Area holds 4,000 bytes (fewer characters outside English). Search result
  columns can truncate long text (verify the cutoff in your account). The processor therefore reads the payload with
  `record.load` or `search.lookupFields` on the row, not from a search column.
- Retry is at-least-once. The receiver must dedupe on the idempotency key. Without that, do not
  retry non-idempotent calls automatically.
- A Map/Reduce `map` call has a governance limit of 1,000 usage units, 5 minutes and 100M
  instructions. A delivery call plus one record update fits, a loop over many rows in one map does
  not. Keep one row per map key.
- Catch every delivery error inside `map` and write the outcome to the row. An error thrown out
  of `map` leaves the row untouched, so it is retried at the next run with the attempt count
  unchanged, which can loop forever on a permanent failure.
- The queue record needs a role permission for the integration role and for the admins who
  re-drive. Set the record's permission model deliberately (see `custom-record-designer`).
- Write the last error as text trimmed to the field length. A long stack trace can fail the
  save, and the failed save hides the original failure.
- Backoff has a cap and jitter. Without a cap the delay passes a day; without jitter every
  failed row retries in the same minute when the far side recovers.
- Purge or archive Done rows on a schedule. The queue is for work in flight, not history
  (use the integration's own log or a saved-search export for history).

## Output
- Record and list XML (or the UI steps), the processor script with `deliver()` and `classify()`
  filled for the actual integration, and the deployment settings.
- The failure classification table for this integration.
- The two alert searches and the dashboard searches, with their criteria.
- The sandbox test table with PASS, FAIL or Not verified and the evidence for each row.

## Example
Request: "Our shipping integration lost three orders last week when the carrier API was down."

Answer shape: the carrier call is a POST that accepts an idempotency header, so retries are safe.
Inline-first: the User Event tries once, on failure writes a queue row with the JSON body and the
Item Fulfillment id. Classification: timeout, 429, 5xx retry; 422 dead. Backoff 5 minutes
doubling to a 6 hour cap, 8 attempts. Processor deployed hourly in sandbox (stop for approval before
production). Alert: search on Status Dead, emailed to the integrations group, no mail when empty.
Dashboard: one portlet for Dead, one for rows waiting over 2 hours. Test table attached with
"Not verified: behaviour when the carrier returns 200 with an error body, no stub for it yet".
