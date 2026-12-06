# N/task task types

From the N/task module pages and the governance table. All N/task objects are server-script only.

| `task.TaskType` | Create-time properties | What it runs | `submit()` units | Status object |
|---|---|---|---|---|
| `SCHEDULED_SCRIPT` | `scriptId`, `deploymentId`, `params` | A scheduled script deployment | 20 | `ScheduledScriptTaskStatus` |
| `MAP_REDUCE` | `scriptId`, `deploymentId` (optional), `params` | A Map/Reduce deployment | 20 | `MapReduceScriptTaskStatus` |
| `CSV_IMPORT` | `mappingId`, `importFile`, `linkedFiles`, `name`, `queueId` | A saved CSV import map | 100 | `CsvImportTaskStatus` |
| `SEARCH` | `savedSearchId`, `fileId` or `filePath` | Saved search exported to a CSV file | 100 | `SearchTaskStatus` |
| `QUERY` | `query` (a `query.Query`), `fileId` or `filePath` | Query exported to a CSV file | 100 | `QueryTaskStatus` |
| `SUITE_QL` | `query` (string), `params` (array of values), `fileId` or `filePath` | SuiteQL exported to a CSV file | 100 | `SuiteQLTaskStatus` |
| `RECORD_ACTION` | see the RecordActionTask page | A record action | 50 | `RecordActionTaskStatus` |
| `WORKFLOW_TRIGGER` | `workflowId`, `recordType`, `recordId`, `params` | Starts a workflow on a record | 20 | `WorkflowTriggerTaskStatus` |
| `ENTITY_DEDUPLICATION` | `entityType`, `dedupeMode`, `masterSelectionMode`, `masterRecordId`, `recordIds` | Merge or delete duplicate entities | 100 | `EntityDeduplicationTaskStatus` |
| `DOCUMENT_CAPTURE` | see the DocumentCaptureTask page | Document capture | not read | `DocumentCaptureTaskStatus` |

`task.create` and `task.checkStatus`: no governance units.

## Parameters worth knowing

- `params` on script tasks: an object of script parameter id to value. On `SUITE_QL`: an array substituted into the query. On `WORKFLOW_TRIGGER`: workflow parameters.
- `fileId` and `filePath` are mutually exclusive.
- `CSV_IMPORT` `queueId` overrides the queue number and needs a SuiteCloud Plus license.
- `ENTITY_DEDUPLICATION` `entityType` of `CUSTOMER` also covers prospects and leads. `masterRecordId` works only with `masterSelectionMode` set to `SELECT_BY_ID`.

## Status values

`task.TaskStatus`: `COMPLETE`, `FAILED`, `PENDING`, `PROCESSING`. Oracle does not describe each in detail. Treat `PENDING` and `PROCESSING` as not finished, and `COMPLETE` and `FAILED` as terminal.

`MapReduceScriptTaskStatus` (read-only): `stage` (a `task.MapReduceStage` value), `status`, `scriptId`, `deploymentId`, `taskId`, and the methods `getPercentageCompleted()`, `getPendingMapCount()`, `getPendingMapSize()`, `getTotalMapCount()`, `getCurrentTotalSize()` (the `getTotal*` and `getPending*` families also cover reduce and summarize; confirm names on the status object page).

## Submit rules by type

| Task | Rule |
|---|---|
| Scheduled script | Deployed ticked, Status Not Scheduled, no unfinished task for the same script id and deployment id. Caller needs SuiteScript Scheduling or Administrator. |
| Map/Reduce | Same unfinished-task rule. Caller needs Administrator, or SuiteScript and SuiteScript Scheduling permissions. Omitting `deploymentId` picks a deployment that is Not Scheduled, Deployed and idle. |
| CSV import | A saved import map must exist. 25,000 record limit, single thread. |
| Search, query, SuiteQL | Output file is overwritten or created in the File Cabinet at `fileId` or `filePath` (confirm overwrite behaviour in your account). |

## Dependent tasks

Oracle's "Create and Submit a Task with Dependent Scripts" sample creates a search task with `savedSearchId` and `filePath`, creates a scheduled script task and a Map/Reduce task with `scriptId`, `deploymentId` and `params`, and calls `searchTask.addInboundDependency(scheduledTask)` and `searchTask.addInboundDependency(mapReduceTask)` before `submit()`. The dependent scripts then run after the search task completes. The pages used do not state the full list of task types that accept dependencies. `addInboundDependency` is documented for search, query and SuiteQL tasks. (verify in your account for others)

## Reading the "no available deployment" situation

Oracle does not publish a message that says "no idle deployment". What the pages do say:

1. A deployment counts as available when it is Not Scheduled, Deployed, and has no unfinished instance.
2. A submit against a busy deployment is not allowed and surfaces as `FAILED_TO_SUBMIT_JOB_REQUEST_1` with a reason text.
3. For simultaneous runs, add deployments of the same script and omit `deploymentId`.

Community reports mention reason texts such as INPROGRESS after the code. Treat those as reports, not documentation. (verify in your account)

Checks, in order: Deployed ticked; Status Not Scheduled; the Map/Reduce Script Status or Scheduled Script Status page shows no running or pending instance of that deployment; the calling role has the needed permissions; the script id and deployment id spell exactly as on the records.
