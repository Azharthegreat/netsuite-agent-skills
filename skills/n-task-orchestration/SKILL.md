---
name: n-task-orchestration
description: Uses the SuiteScript 2.1 N/task module to start background work from a script: Map/Reduce and scheduled script deployments, CSV imports, saved search and SuiteQL exports, with task.checkStatus polling, parameter passing, dependent tasks and the deployment-availability rules behind submit failures. Use when someone says "start a Map/Reduce from a Suitelet", "task.create", "task.checkStatus", "FAILED_TO_SUBMIT_JOB_REQUEST_1", "no available deployment", "submit a script from a user event", or "run a CSV import from a script".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# N/task orchestration

`task.create(...).submit()` looks like one line and fails for reasons that are not in the call: the deployment is still running from the last click, the status is Testing, the calling role lacks SuiteScript Scheduling, or the parameter id does not exist on the script. This skill picks the right task type, sets the deployment up so a second submit works, passes parameters that arrive, and checks status without wasting governance or time.

## When to use
- A Suitelet, user event, RESTlet or scheduled script must start long work and return quickly.
- A submit throws `FAILED_TO_SUBMIT_JOB_REQUEST_1` or the job never starts.
- A script needs to know whether a task finished, failed or is still running.
- Work must run in sequence: export, then process.

## Workflow
1. **Choose the task type** from the table in `references/task-types.md`. Records to process: Map/Reduce (`MAP_REDUCE`). One ordered routine: `SCHEDULED_SCRIPT`. CSV in, records out: `CSV_IMPORT`. Saved search to CSV: `SEARCH`. SuiteQL to CSV: `SUITE_QL`.
2. **Create the deployment the task will use.** Deployed ticked, Status Not Scheduled. The calling role needs Administrator, or SuiteScript plus SuiteScript Scheduling permissions. For Map/Reduce, Oracle says the job runs with the user and role of the calling script. For a scheduled script, the deployment page says Execute As Role is always Administrator, and the submit page does not say which identity an API-submitted run uses (verify in your account).
3. **Decide how many can run at once.** A deployment accepts a new submit only when no unfinished instance of that script id and deployment id exists. For overlapping runs, create several deployments of the script and omit `deploymentId`: the system then picks one that is Not Scheduled, Deployed and idle. For one run at a time, name the deployment and treat the failure as "already running".
4. **Create the script parameters** the job reads, before passing them. `params` is an object keyed by script parameter id, for example `{ custscript_example_batch_id: 123 }`. Oracle says the script parameters must exist before you pass them, so create them first.
5. **Submit inside a try/catch.** Log `e.name` and `e.message` plus the script id, deployment id and parameter keys (not values that may be sensitive). Decide what the caller sees: "already running, try again" for the unfinished-instance case, a real error otherwise.
6. **Keep the task id.** `submit()` returns a string task id. Store it where the next step can find it (a field on the record, a custom record, or the redirect URL). If a Map/Reduce or scheduled script resubmits itself, no task id is returned, because the submit waits until the run ends.
7. **Check status without a loop.** `task.checkStatus({ taskId })` returns a status object and costs nothing. Compare `.status` with `task.TaskStatus.COMPLETE`, `FAILED`, `PENDING`, `PROCESSING`. Oracle's samples call it once. Do not spin in a loop in the submitting script: it burns the caller's time and units. Check on the next page load, in a status Suitelet, or in a later scheduled run.
8. **Chain work with dependencies when it exists.** Search, Query and SuiteQL tasks accept `addInboundDependency(task)` for scheduled or Map/Reduce tasks that must wait for the export. Add dependencies before `submit()`.
9. **Budget the units.** `submit()` costs 20 (scheduled, Map/Reduce, workflow trigger), 50 (record action) or 100 (CSV import, search, query, SuiteQL, entity deduplication). `task.create` and `task.checkStatus` cost nothing.
10. **Test and stop.** In sandbox, submit twice quickly and confirm the second behaves as designed. Ask the user before submitting anything that writes data in production.

Use `templates/task-helpers.js`.

## Rules
- `task.create({ taskType })`: `taskType` is required and comes from `task.TaskType`: `CSV_IMPORT`, `DOCUMENT_CAPTURE`, `ENTITY_DEDUPLICATION`, `MAP_REDUCE`, `QUERY`, `RECORD_ACTION`, `SCHEDULED_SCRIPT`, `SEARCH`, `SUITE_QL`, `WORKFLOW_TRIGGER`.
- `deploymentId` and `scriptId` apply to `SCHEDULED_SCRIPT` and `MAP_REDUCE`. Omitting `deploymentId` for Map/Reduce selects an available deployment.
- `task.checkStatus` takes an options object: `task.checkStatus({ taskId })`. One Oracle Map/Reduce sample passes the id bare, so use the documented form.
- `task.TaskStatus` values are `COMPLETE`, `FAILED`, `PENDING`, `PROCESSING`. `MapReduceScriptTaskStatus.stage` returns a `task.MapReduceStage` value.
- Status Testing: `ScheduledScriptTask.submit()` will not queue it. Status Scheduled: no on-demand submit.
- `SearchTask` and `QueryTask` and `SuiteQLTask` export to a file: set `fileId` or `filePath`, not both. Setting both is an error.
- `CsvImportTask`: needs a saved import map made in the Import Assistant. Limited to 25,000 records per import, runs single thread and single queue, and uses only the saved field mappings. 2-step assistants such as budget and single journal entry are not supported.
- `submit()` can fail with `FAILED_TO_SUBMIT_JOB_REQUEST_1` and a message "Failed to submit job request: {reason}". Oracle documents the code, not a catalogue of reasons. Read the reason text.
- Submitting several scheduled scripts at once or in rapid succession may leave tasks not Queued. Resubmit if that happens.
- Submission does not guarantee a start. The job waits behind others in the queue.
- Server scripts only. N/task is not available in client scripts.

## Output
1. The helper or the code at the call site, with try/catch and parameter ids.
2. The deployment setup: how many, status, who may submit.
3. How the caller learns the result: where the task id is stored, who calls `checkStatus`.
4. A unit total for the calling script.
5. The failure messages shown to the user for "already running" and "failed".
6. A line for anything not verified.

## Example
Request: "A button on the order page starts a Map/Reduce to rebuild prices. Clicking twice throws an error."

Answer shape: a Suitelet behind the button creates the task with `deploymentId` omitted and three deployments of the script, so two clicks can run side by side. The button's Suitelet catches `FAILED_TO_SUBMIT_JOB_REQUEST_1`, shows "A rebuild is already running" when every deployment is busy, and otherwise shows the task id. A second request page calls `task.checkStatus({ taskId })` and prints `status` and `stage`. The submitter's role holds the SuiteScript Scheduling permission. Tested in sandbox.
