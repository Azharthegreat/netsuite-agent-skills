# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- chapter_N3361671.html : Scheduled Script Best Practices (no recovery points or yielding in 2.1, use Map/Reduce for multi-record work, scheduling advice)
- section_N3351480.html : Script Type Usage Unit Limits (Scheduled 10,000)
- section_1490041886.html : Scheduled Script Handling of Server Restarts (restart from the beginning, context.type 'aborted')
- section_1508948655.html : Scheduled Script Deployment Record (Deployed, Status, Log Level, Execute as Role, Priority, Schedule subtab)
- section_1508948660.html : Scheduling a One Time or Recurring Scheduled Script Submission (15 minute times, submit versus run)
- section_1508948669.html : Submitting an On-Demand Scheduled Script Instance from Another Script (conditions, task code)
- section_460871520995.html : ScheduledScriptTask.submit() (20 units, FAILED_TO_SUBMIT_JOB_REQUEST_1, unfinished task rule, self-resubmission, permissions)
- section_4392320106.html : task.create(options) (params, scriptId, deploymentId)
- section_4392318707.html : task.ScheduledScriptTask (params example)
- section_4345805891.html : task.checkStatus(options)
- section_157072844224.html : SuiteScript 2.1 API Governance (submit 20, record load, create, save and submitFields by record category)
- section_4296661153.html : Script.getRemainingUsage() (no units consumed)
- section_4407979858.html : Scheduled script execute entry point (context.type)
- section_4480364878.html : Map/Reduce Governance (yielding, 10,000 unit soft limit)
- section_4659353312.html : Scheduled Script Status Page (statuses, 30 day retention)

## Not verified

- A wall-clock time limit for a SuiteScript 2.1 scheduled script. The pages used state the unit limit only.
- The exact string values of `context.InvocationType` beyond `'aborted'` shown in Oracle's restart sample. The list SCHEDULED, ON_DEMAND, USER_INTERFACE, ABORTED, SKIPPED came from search results, and the meaning of SKIPPED was not read.
- Whether a script can write a script parameter value back to its deployment. Not described on the pages used.
- `runtime.getCurrentScript().id` and `.deploymentId` as the source of the script and deployment ids. Standard use, not read from a page in this pass.
- The `internalidnumber` search filter name and the 1,000 row `getRange` maximum. Standard SuiteScript usage, confirm in your account.
- Units charged by `ResultSet.getRange`. Not read in this pass. The template relies on `getRemainingUsage` rather than a computed figure.
- The exact failure text when two chains overlap. Oracle documents only the code and the generic message.
