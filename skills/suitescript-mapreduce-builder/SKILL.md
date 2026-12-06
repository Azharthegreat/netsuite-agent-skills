---
name: suitescript-mapreduce-builder
description: Designs and writes a SuiteScript 2.1 Map/Reduce script for a bulk job, with the right keys, idempotent writes, a summarize stage that reports every error, governance per stage and sane deployment settings. Use when someone asks to "process thousands of records", "convert a scheduled script to map/reduce", "write a map/reduce", or when a bulk script hits SSS_USAGE_LIMIT_EXCEEDED, runs out of units or silently skips records.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteScript Map/Reduce Builder

Bulk scripts fail in three quiet ways: one record throws and the rest of the batch is lost, a restart processes the same record twice, or the error is thrown in map and nobody ever reads it because summarize only logs totals. This skill designs the job so each unit of work is small, safe to repeat, and every failure reaches the summarize stage and a human.

## When to use
- A job touches more than a few hundred records, or a scheduled script is running out of governance units.
- The user wants records grouped (for example all invoices of one customer) and processed in parallel.
- An existing Map/Reduce loses errors, double-processes after a restart, or hits a per-function limit.

Not for a single record or a small list: use a User Event, a Suitelet or a scheduled script. See `suiteflow-vs-suitescript-decider` if the right script type is unclear.

## Workflow
1. **Pin the job down.** Ask: what is the unit of work (one record, one customer, one file line), what is the input set and how big, what is written, and what must never happen twice. Stop and ask if the unit of work is unclear.
2. **Choose the input.** Prefer returning a reference or object instead of running a search inside `getInputData`. Options verified in Oracle's docs: a `search.create(...)` object, `{ type: 'search', id: ... }`, a `query.create(...)` object, `{ type: 'suiteql', query: '...', params: [...] }`, an array, an object, a file line by line. For SuiteQL each row reaches map as JSON and the columns are in `JSON.parse(context.value).values` (an array, in select order). For a search, the row is `JSON.parse(context.value)` with `id` and `values.<column>`.
3. **Choose the key.** The key is the unit that reduce will receive together. Key by the record you will write, not by a shared parent, so two parallel jobs never edit the same record. Keys are strings of at most 3,000 characters, so pass data in values. If no grouping is needed, skip reduce and write in map.
4. **Make the write idempotent.** Select only unprocessed rows in the input query (a flag or status filter), write absolute values (set a flag, set a status), and set the flag in the same save as the real change. Never increment or append. Where a create is involved, check for an existing record by external id before creating when `isRestarted` is true. Keep Buffer Size at 1.
5. **Budget the units.** Use `references/governance-limits.md`. Each function call has its own hard cap: map 1,000, reduce 5,000, getInputData and summarize 10,000. Work out the worst case per call. Example: a transaction `record.load` (10) plus `Record.save` (20) is 30, so map can handle about 33 of them. If a reduce key can hold hundreds of values, check `getRemainingUsage()` inside the loop and defer the rest.
6. **Write `summarize` first.** It must read `inputSummary.error`, `mapSummary.errors` and `reduceSummary.errors`, count them, log each (capped), and notify when the count is above zero. The template does all three.
7. **Set `config`** in the returned object: `retryCount` (0 to 3) and `exitOnError` (default false). Use `retryCount` 1 only when the write is idempotent.
8. **Fill the deployment settings** from `references/deployment-settings.md`: concurrency limit, buffer size, yield after minutes, priority, log level, parameters.
9. **Show the plan, then the script, then stop.** Deploying, running or scheduling the script in an account is a write. Ask the user before any deploy, and run in sandbox first with a small input (for example `t.id >= <a recent id>`) before the full set.

## Rules
- Do not run a search inside `getInputData` and return rows. Oracle's best practice warns of a higher risk of timeout; return the search or query object.
- Hard caps apply per invocation, not per script run: exceeding one throws `SSS_USAGE_LIMIT_EXCEEDED` and ends that invocation. There is no cap on total deployment duration.
- Soft limits (10,000 units per map or reduce job, Yield After Minutes) are checked only after a function finishes and cause a graceful yield. You cannot force a yield from code.
- Persisted data (unmapped plus unreduced plus reduce output) is capped at 200 MB. A wide search with many columns uses it fast. Select only the columns you need.
- Values over 10 MB raise `VALUE_LENGTH_IS_OVER_10_MB`. Keys over 3,000 characters raise `KEY_LENGTH_IS_OVER_3000_BYTES`.
- `context.write` output of a restarted batch is discarded by the framework, but every other side effect (record saves, emails, outbound calls) can repeat. Guard those yourself.
- An uncaught error in `getInputData` skips straight to summarize with the message in `inputSummary.error` (a serialized string). In map or reduce, the default is to end that invocation and move on; the error lands in `mapSummary.errors` or `reduceSummary.errors`.
- `exitOnError: true` leaves the stage and jumps to summarize after retries are used up. Use it when one failure means the rest of the data is suspect.
- Error iterators yield `(key, error)` where `error` is a serialized string. `JSON.parse` it, then read `name` and `message`. Return `true` from the callback to continue.
- Execute As Role is Administrator and cannot be changed. There is no Audience for Map/Reduce deployments.
- Concurrency Limit applies to map and reduce only. The account's processor allotment caps it, so a value higher than the account limit is lowered.
- User Event scripts triggered by the job run on top of your own budget. Their time and usage do not count toward the Map/Reduce limits, but they still slow the job and can fail it. Consider that when writing records that carry heavy User Events.
- SuiteQL: Oracle's `runSuiteQL` page says it returns at most 5,000 results; use `runSuiteQLPaged` for more. Oracle's "Using SuiteQL with the N/query Module" page adds a separate cap of 100,000 results across all pages when SuiteAnalytics Connect is not enabled. Oracle does not say whether either limit applies to the `suiteql` reference in `getInputData`. Verify in your account before relying on one run for more than 5,000 rows.

## Output
1. A short design note: unit of work, key, what is written, why it is safe to repeat, worst-case units per call.
2. The script, based on `templates/mapreduce-bulk-job.js`, with the query, field ids and write replaced.
3. A deployment settings table (concurrency, buffer size, yield, priority, log level, parameters).
4. A test plan: sandbox, small input first, one forced error to prove summarize reports it, one forced restart or rerun to prove idempotence.
5. Anything not verified, marked "verify in your account".

## Example
Request: "Every night, set a processed flag on unprocessed invoices and write a note, there are about 40,000."

Answer shape: unit of work is one invoice; input is SuiteQL filtered on the flag so reruns skip finished rows; key is the customer id so the reduce can write per customer, with a per-call units check that defers the rest when `getRemainingUsage()` drops below a reserve; writes are `submitFields` with absolute values (10 units each on a transaction, so about 490 per reduce call at most); summarize logs usage, concurrency, yields and every error and emails a summary when errors exist; concurrency 2 to start; a sandbox run limited to a recent id range comes first. Ends with "Ready to deploy to sandbox? Reply yes and give me the account and script owner."
