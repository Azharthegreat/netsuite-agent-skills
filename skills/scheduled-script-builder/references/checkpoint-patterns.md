# Checkpoint patterns for scheduled scripts

A checkpoint is the smallest value that lets the next pass skip finished work. Pick the pattern by what must survive.

| Pattern | Survives next pass | Survives crash or restart | Cost per write | Use when |
|---|---|---|---|---|
| Parameter in `task.create({ params })` | Yes | No (a restart reruns the instance with its original params) | none beyond `submit()` (20 units) | The job is idempotent and a rerun of one batch is acceptable |
| Custom record row | Yes | Yes | save 4 units (custom record), load 2 | The job must not repeat finished batches, or an audit trail is wanted |
| "Done" flag on each source record | Yes | Yes | the record update (2 to 20 units) | The source records are yours to change and each one is independent |

Unit costs are from Oracle's SuiteScript 2.1 API Governance table. Confirm them there before relying on a total.

## Parameter checkpoint

1. Create a script parameter on the script record, for example `custscript_example_last_id` (Integer Number). Parameters passed by `task.create` must already exist on the script.
2. The first run, started by the timed deployment, reads it as empty and starts at 0.
3. Each continuation passes `{ custscript_example_last_id: lastId }`.
4. Oracle's example sets `params` as an object on the task after `task.create`.

Writing a parameter value back to the deployment record from the running script is not described in the Oracle pages used here. Do not depend on it. (verify in your account)

## Custom record checkpoint

Fields on a custom record type `customrecord_example_checkpoint`:

| Field id | Type | Holds |
|---|---|---|
| `name` | free text | The job name, for example `close-stale-cases` |
| `custrecord_example_cp_last_id` | Integer | Last internal id fully processed |
| `custrecord_example_cp_pass` | Integer | Pass number in the current chain |
| `custrecord_example_cp_status` | List | Running, Complete, Failed |

Read the row at the start (a search on `name`), update it with `record.submitFields` after each finished batch (2 units for a custom record), and mark Complete on the last pass. Creating the record type is a customization: ask the user before deploying it to production.

## Choosing the batch query

- Order by internal id ascending and filter `internalidnumber` greater than the checkpoint. The id is stable, unique and indexed, so a record added during the run is picked up by the next pass or the next night.
- Do not order by a field that changes while you process (a status you are updating). Records then move in and out of the filter.
- Fetch a fixed number per `getRange` call (1,000 is the usual maximum for that call; verify in your account) and loop until the budget guard trips or the page is empty.

## What "done" means on the last pass

An empty batch is the stop signal. Do not re-queue when the batch is empty. Log "complete" with the final count and, if you use a record, set its status.

## Failure cases to test

- Abort between two records: the rerun reprocesses at most the in-flight record. Is that safe?
- Two chains running at once (the timed deployment fires while a continuation is still unfinished): the second `submit()` fails because an unfinished task exists. Decide whether to skip or wait.
- The pass cap is reached with work left: log an error naming the checkpoint so a person can resume.
