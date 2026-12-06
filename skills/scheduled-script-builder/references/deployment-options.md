# Scheduled script deployment options

From Oracle's Scheduled Script Deployment Record, Scheduling, Submitting On-Demand, and Best Practices pages.

## Fields

| Field | Behaviour |
|---|---|
| Deployed | Unticked: the script does not run, even with a schedule, and cannot be submitted from a script. |
| Status | **Testing**: run it in the SuiteScript Debugger as a deployed script (owner only). **Scheduled**: single or recurring runs from the Schedule subtab, no on-demand submission. **Not Scheduled**: submit on demand with Save and Execute or the `task.ScheduledScriptTask` API, one on-demand instance at a time. |
| Log Level | Debug for testing. Audit, Error or Emergency in production. |
| Execute as Role | Always Administrator for scheduled deployments. Cannot be changed. |
| Priority | High, Standard (default), Low. High jobs go to the front of the line. |
| Queue | Deprecated. Applies to deployments older than SuiteCloud Processors. |

## Schedule subtab

- Single event, daily, weekly, monthly, yearly. A start date is required for one-time or recurring schedules.
- Daily repeat: every N minutes or hours until the day ends, then it restarts on the next scheduled day. End By sets the last submission, No End Date keeps it going.
- Times can be set every 15 minutes.
- The schedule says when to submit the script, not when it starts. Expect a delay behind other queued jobs.
- Submitted from the UI schedule, the script runs as the System user with administrator permissions.

## Best practice from Oracle

- Scheduled and Not Scheduled deployments share one processor pool. The number of pending instances is the throughput limit.
- For an all-day hourly job: start 12:00 am, repeat every hour, no end date, Log Level Error, Execute as Administrator. A start time such as 2:00 pm means it will not resume until 2:00 pm the next day.
- Where possible, schedule between 2 AM and 6 AM Pacific. Submissions between 6 AM and 6 PM Pacific may run slower.
- Too many pending scripts create a backlog and hurt performance.

## Statuses on the Scheduled Script Status page

Pending, Processing, Retry, Deferred, Complete, Failed, Canceled. They differ from the deployment page statuses. Execution details are deleted after 30 days. A Retry status means the script retries on its own and no new deployment is needed.

## Two-deployment layout for a re-queuing script

| Deployment | Status | Role in the chain |
|---|---|---|
| `customdeploy_example_start` | Scheduled (nightly) | Starts pass 1 |
| `customdeploy_example_next` | Not Scheduled | Receives each continuation from `task.create` |

Both are Deployed. The continuation id is passed to the script through a script parameter so no id is hard-coded.
