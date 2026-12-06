# Map/Reduce deployment settings

Values from Oracle's Map/Reduce Script Deployment Record page and related topics.

| Field | Default | Allowed | Guidance |
|---|---|---|---|
| Status | Not Scheduled | Scheduled, Not Scheduled, Testing | Testing lets only the script owner test without submitting. Use Not Scheduled until the first sandbox run is clean |
| Deployed | not stated | checkbox | Must be checked for the deployment to be submitted. When unchecked, scheduled times are ignored |
| Log Level | Debug | Debug, Audit, Error, Emergency | Debug while testing. Go to Audit or Error in production: a company is limited to 100,000 N/log calls per 60 minutes across all scripts and NetSuite raises the level of a script that logs too much |
| Execute As Role | Administrator | fixed | Cannot be changed for map/reduce |
| Concurrency Limit | 2 | positive integer, capped at the account's processor allotment | Number of map jobs and of reduce jobs (5 means 5 map and 5 reduce jobs). Applies to map and reduce only. Start low and raise it after a clean run |
| Buffer Size | 1 | 1, 2, 4, 8, 16, 32, 64 | Number of key/value pairs flagged per cycle before progress is saved. Higher values raise the chance of duplicate processing after a restart. Leave at 1 for anything that writes records |
| Yield After Minutes | 60 | 3 to 60 | Soft time limit, checked after each function call |
| Priority | Standard | High, Standard, Low | Order in which the scheduler sends jobs to the processor pool. Applies to all jobs of the deployment |
| Submit All Stages At Once | Enabled | on or off | When off, each stage waits for the previous one. Oracle suggests clearing it only for low-priority deployments |
| Audience | n/a | not available | Map/reduce deployments have no Audience subtab |

Only one unfinished instance of a deployment exists at a time. To run two copies in parallel, create a second deployment.

## `retryCount` and `exitOnError`

Set in the `config` object of the returned entry points, not in JSDoc tags and not on the deployment record.

```javascript
return {
    config: { retryCount: 2, exitOnError: false },
    getInputData, map, reduce, summarize
};
```

- `retryCount`: integer 0 to 3, map and reduce only. Retries per key/value pair left uncertain.
  - After an uncaught error the exact pair is known and is retried up to the limit. The counter resets when the job moves to a new pair.
  - After an application server restart the framework cannot tell which pair failed and retries all pairs flagged but not marked complete.
  - Without `retryCount`, a restart reprocesses uncertain pairs, but an uncaught error does not restart the pair.
- `exitOnError`: true or false, default false, uncaught errors only, evaluated after `retryCount`. True leaves the stage and moves to summarize once retries are used up. It has no effect on application server restarts.

## SDF fragment for concurrency

Verified fragment from Oracle's SDF topic. Everything else in the object XML comes from your own project.

```xml
<scriptdeployment scriptid="customdeploy_example_mr">
    <title>Example deployment</title>
    <isdeployed>T</isdeployed>
    <loglevel>AUDIT</loglevel>
    <runasrole></runasrole>
    <status>NOTSCHEDULED</status>
    <concurrencylimit>5</concurrencylimit>
</scriptdeployment>
```

If the value is higher than the target account's limit, SDF lowers it at deploy time. Exported XML keeps your source value.

## Parameters

Parameters set on the script record are read with `runtime.getCurrentScript().getParameter({ name: 'custscript_example_mr_min_id' })`. Script parameter ids are lowercase, no spaces, at most 30 characters. A parameter with no Preference set is a deployment-level parameter, so each deployment can carry its own value. For a sender used with `N/email`, create the parameter as List/Record and point it at Employee, so the value is an Employee internal id.

## Non-obvious interactions

- Two parallel jobs that save the same record can collide. Key by the record you write so one job owns it. The exact error text you see for a collision depends on the record type, so verify in your account.
- If retryCount is above 0 and the write is not idempotent, a retry repeats the side effect.
- Raising concurrency raises the speed of map and reduce, not of getInputData and summarize, which are serial.
