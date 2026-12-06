# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4345787858.html : N/task Module (members, task and status objects, enums)
- section_4392320106.html : task.create(options) (all parameters, TaskType usage, fileId and filePath exclusion)
- section_4345805891.html : task.checkStatus(options) (options.taskId, supported task types, no governance)
- section_4345807357.html : task.TaskStatus (COMPLETE, FAILED, PENDING, PROCESSING)
- section_4345806937.html : task.TaskType
- section_453639770507.html : MapReduceScriptTask.submit() (20 units, FAILED_TO_SUBMIT_JOB_REQUEST_1, self-resubmission, required permissions)
- section_460871520995.html : ScheduledScriptTask.submit() (20 units, Testing and Scheduled status behaviour, permissions)
- section_1508887826.html : Submitting an On-Demand Map/Reduce Script Deployment from a Script (availability rules, omitting deploymentId, multiple deployments, job runs with the calling script's user and role)
- section_1508948669.html : Submitting an On-Demand Scheduled Script Instance from Another Script
- section_4345798404.html : task.MapReduceScriptTask
- section_460753112791.html : MapReduceScriptTaskStatus.stage
- section_4345798668.html : task.CsvImportTask (25,000 records, single thread, saved import map)
- article_0111021344.html : Create and Submit an Asynchronous Search Task and Export the Results into a CSV File
- article_0110042535.html : Create and Submit a Task with Dependent Scripts (addInboundDependency sample)
- article_0110070608.html : Create and Submit a Map/Reduce Script Task
- section_157072844224.html : SuiteScript 2.1 API Governance (submit units by task type)
- section_159223847318.html : SuiteQLTask.submit() (FAILED_TO_SUBMIT_JOB_REQUEST_1 listing)

## Not verified

- A published message for "no idle deployment". Not found. The skill describes the documented availability rules and the generic `FAILED_TO_SUBMIT_JOB_REQUEST_1` error.
- Reason strings after that code (for example INPROGRESS). Seen only in community discussion titles, not read.
- The full property lists of `RecordActionTask` and `DocumentCaptureTask`, and `DocumentCaptureTask.submit()` governance.
- The complete set of task types that accept `addInboundDependency`, and its options beyond the sample.
- Whether a search, query or SuiteQL task overwrites an existing output file.
- Names of every `MapReduceScriptTaskStatus` method beyond those returned by a search of the object page.
- Values of `task.MapReduceStage`. A search result suggested GET_INPUT, MAP, SHUFFLE, REDUCE, SUMMARIZE. The template uses the enum, not the strings.
