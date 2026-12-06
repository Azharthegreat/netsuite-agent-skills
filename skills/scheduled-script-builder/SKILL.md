---
name: scheduled-script-builder
description: Designs SuiteScript 2.1 scheduled scripts that finish large jobs inside the 10,000 unit governance limit by checkpointing progress and re-queuing themselves with N/task, handles restarts, sets the deployment schedule correctly, and says when to switch to Map/Reduce instead. Use when a scheduled script stops with SSS_USAGE_LIMIT_EXCEEDED, "scheduled script runs out of governance", "how do I yield a scheduled script", "scheduled script restarted and did the work twice", or "scheduled script deployment will not run".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Scheduled script builder

A scheduled script has 10,000 usage units for the whole run and, in SuiteScript 2.1, no yield and no recovery point. A nightly job that worked on 500 records dies on 5,000. After a server restart the script starts again from the top, so anything not safe to repeat gets done twice. This skill decides whether a scheduled script is the right tool, and if it is, builds it so it stops cleanly, remembers where it got to, and queues its own next pass.

## When to use
- A scheduled script hits its governance limit or needs to process more than one pass of records.
- A job must be restartable after a restart or error without duplicating work.
- A deployment never runs, runs at the wrong time, or cannot be submitted from another script.
- Someone must choose between a scheduled script and Map/Reduce.

## Workflow
1. **Decide the script type first.** Oracle's guidance: use Map/Reduce rather than a scheduled script for any scenario that processes multiple records where the logic can be split into lightweight pieces. A scheduled script fits when the job is one long, ordered, interdependent routine, or a single short task. If the work is "for each of many records, do a small thing", stop here and use `suitescript-mapreduce-builder`. Map/Reduce yields on its own.
2. **Make one pass idempotent.** After a restart the script runs again from the start of that instance, and `context.type` is `'aborted'`. Design each record's update so a second attempt changes nothing: filter on a "done" flag, check before create, key external calls with an id.
3. **Pick the checkpoint.** The value that says "everything up to here is done", usually the last internal id of a search ordered by internal id. Store it in one of two places (see `references/checkpoint-patterns.md`): a script parameter passed to the next run through `task.create({ params })`, or a custom record row written after each batch. The custom record survives a crash; the parameter does not.
4. **Query so the checkpoint is the filter.** Search with `internalidnumber` greater than the last id, sort by internal id ascending, and fetch a batch. The next pass starts after the checkpoint, so you never need an offset.
5. **Guard the budget inside the loop.** Before each record call `runtime.getCurrentScript().getRemainingUsage()`. Stop when it falls below a reserve that covers the re-queue (20 units for `submit()`) plus one more record and the checkpoint write. `getRemainingUsage` is free.
6. **Re-queue.** When stopping with work left, `task.create({ taskType: task.TaskType.SCHEDULED_SCRIPT, scriptId, deploymentId, params }).submit()`. `submit()` costs 20 units. If a scheduled script resubmits itself, the new submission waits until the current run ends and no task id comes back. Cap the number of passes so a bug cannot queue forever.
7. **Use a separate on-demand deployment for the continuation.** A deployment can be submitted from a script only when Deployed is ticked, Status is Not Scheduled, and no unfinished instance exists. Keep the timed deployment (Status Scheduled) as the starter and a second deployment of the same script (Not Scheduled) as the continuation.
8. **Set the schedule.** Deployments are submitted at the scheduled time, not necessarily run then. See `references/deployment-options.md`. Hourly all-day jobs: start at 12:00 am, repeat every hour, no end date. Log Level Error in production.
9. **Log what a human needs.** Pass number, last id, records done, remaining units. Not record contents.
10. **Test small.** In sandbox, set the batch size to 5 and the pass cap to 3 and watch the chain on the Scheduled Script Status page. Ask the user before running against production data or before ticking Deployed in production.

Starting point: `templates/scheduled-requeue.js`.

## Rules
- Governance for a scheduled script is 10,000 units across all actions in one execution. SuiteScript 2.1 has no method for recovery points or yielding.
- A restart reruns the instance from the beginning. NetSuite detects the stop and restarts when resources are ready. Branch on `context.type === 'aborted'` if the restart needs different logic.
- `ScheduledScriptTask.submit()` costs 20 units and throws `FAILED_TO_SUBMIT_JOB_REQUEST_1` ("Failed to submit job request: {reason}") when the task cannot be submitted.
- Only one unfinished task can exist for the same script id and deployment id. Self-resubmission is held until the current execution finishes.
- A deployment with Status Testing is not placed in the queue by `submit()`. Scheduled status queues by the deployment's times, and on-demand submission is not allowed for it.
- Roles: only Administrator or a role with SuiteScript Scheduling can run a scheduled script through the API. If a user event submits the task, the user event must be started by such a role. Scheduled deployments execute as Administrator and the role cannot be changed.
- `params` keys must be script parameters that already exist on the script record.
- Record costs differ by type: a custom record load or create is 2 units, a save 4; other standard records 5 and 10; transactions 10 and 20. Do the sum before choosing a batch size.
- Do not split a job by guessing a record count per run. Use `getRemainingUsage`.
- Do not store a checkpoint by editing the script file or by hard-coding an id.
- If the job processes hundreds of thousands of records or one record at a time is slow, a chain of scheduled passes queues one at a time. Map/Reduce can run in parallel. Prefer it.

## Output
1. The script file with the checkpoint, the guard, and the re-queue, using the template.
2. The parameter and custom record definitions (ids, types).
3. The two deployments: id, status, schedule, log level, and which one starts the chain.
4. A unit estimate per record and the resulting batch size.
5. A test plan for abort, restart, and a final pass with no work left.
6. A line for anything not verified.

## Example
Request: "The nightly script that closes stale cases dies at about 900 cases with SSS_USAGE_LIMIT_EXCEEDED."

Answer shape: ask whether each case is independent (it is), so recommend Map/Reduce first. If the user needs a scheduled script, filter cases by `internalidnumber` greater than the checkpoint, process in internal id order, stop when remaining usage drops below 300, write the last id to a checkpoint record, and submit the continuation deployment with the last id as a parameter. A nightly deployment starts the chain, the continuation deployment is Not Scheduled, and the pass cap is 20. Sandbox first.
