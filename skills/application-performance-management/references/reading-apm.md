# Reading APM, tool by tool

All tools are under Customization > Performance and depend on the APM SuiteApp (SuiteApp).
Source tags: Docs = stated on an Oracle Help Center page in `sources.md`. Verify = confirm in
your account.

## Tools and menu paths (Docs)
| Tool | Shows | Drill-down |
|---|---|---|
| Performance Health Dashboard | Issues for record pages, scripts, saved searches, integrations, processors | Tile, then table, then Investigate link |
| Record Pages Monitor | Tiles of record operations with median time and record counts (up to 20 tiles, 10 most used by default) | Click a graph point to Page Time Summary |
| Page Time Summary | Total script and workflow time per record type and per instance, up to 30 days | View icon to Page Time Details |
| Page Time Details | One operation at one date and time, timeline and instance table | Click a script name to SuiteScript Analysis |
| SuiteScript Analysis | History and performance of scripts and plug-ins | View Logs, Profiler Details |
| Search Performance Analysis | Saved search tiles with median execution time, timeout rate, request and user counts | Tile to Search Performance Details |
| Search Performance Details | Summary lists, charts and logs for one saved search | Saved Search Logs popup exports CSV |
| SuiteCloud Processors Monitor | Health of map/reduce and scheduled script jobs on SuiteCloud Processors (replaces Script Queue Monitor) | SuiteCloud Processor Job Details |
| SOAP Web Services Analysis, REST Web Services Analysis | Top operations and record processing | Profiler Details (SOAP) |
| Concurrency Monitor | Web services and RESTlet concurrency | Concurrency Details dashboard |
| APM Setup | Roles and employees allowed in; Top 10 Most Utilized portlet option | |

## Performance Health Dashboard issue types (Docs)
| Process | Issue |
|---|---|
| Record Pages | High Median Response Time |
| Scripts | High Error Rate; Deployments over 100 (standards update) |
| Saved Searches | High Median Request Time; High Timeout Rate |
| Integrations | High Error Rate; High Error Rate for Account or User Concurrency; High Median Time per Record; Unsupported WSDL Version; Requests Near Concurrency Limit |
| Processors | High Average Wait Time; High Rate of Failed Jobs; Low Usage of Reserved Processors |

Process-specific columns: Record Pages (Record Type, Operation), Scripts (Script Name, Deployment
ID, Stage for map/reduce), Saved Searches (Saved Search, Record Type), Integrations (Integration,
Operation). **Snooze** hides an issue you are tracking. Numeric cutoffs are mostly not published;
two are: more than 100 deployments, and reserved processors below 50 percent.

## SuiteScript Analysis filters (Docs)
Start and end date and time, Type of script or plug-in, then Name (filled after Type). Extra
filters appear by type: Client Event Type for client scripts, Map/Reduce Stage for map/reduce,
Context for user event scripts.

Supported script types: Bundle Installation, Client, Map/Reduce, Mass Update, Portlet, RESTlet,
Scheduled, SDF Installation, Suitelet, User Event, Workflow Action. Supported plug-in types:
Custom GL Lines, Payment Gateway, Revenue Management, Tax Calculation.

## Reading SuiteScript Details (Docs)
- **Total Time**: seconds the script ran; median across runs in the window.
- **Usage Count**: governance units used.
- **URL Requests, Search Calls, Record Operations**: counts per run.
- **View Logs** columns: Date and Time, user, Role ID, Record ID, Context, Includes Errors, Profiler
  Details link.
- High usage, search calls or record operations relative to time points at the cause. Includes
  Errors explains odd timings.

## Reading Page Time Details (Docs)
Client phases: Header (render the head element), Render (rest of the page), Init (Page Init time).
Server side shows scripts and workflows. Page Time Summary measures per record and script, not per
API call, and logs UI changes only.

## Concurrency Monitor (Docs)
Overview fields: Concurrency Limit (set by service level and SuiteCloud Plus licenses, requests
beyond it are rejected), Peak Concurrency (estimate), Close to the Limit Rate, Over the Limit Rate,
Error Rate. Concurrency is enforced at account level for web services and RESTlets combined (since
2017.2). Oracle recommends integrations retry on concurrency errors, and token-based
authentication so one token can use the whole account limit. On the Integration Governance page the
usage figures can be inaccurate; Oracle says they correct themselves after 30 days.

## Script time limits (Docs)
Examples: user event and client scripts 300 seconds; map/reduce input and summarize stages 3,600
seconds; reduce stage 900 seconds. Exceeding a limit throws SSS_TIME_LIMIT_EXCEEDED. Confirm the
current table on the Script Execution Time Limits page before quoting a figure.

## Oracle performance guidance for scripts (Docs)
Combine similar scripts, inactivate unused deployments, use execution context filters, do not save
a record several times in afterSubmit, do not load and submit a record in beforeSubmit, minimise
load, search and save calls, drop unused search columns, prefer starts with, between and within
over contains and formulas, set the log level to ERROR or EMERGENCY after testing.

## What APM does not do (Docs)
Cannot customise layout, send abnormal-performance emails, tell whether a script is slow because of a
slow search, identify which part of a script is slow, offer a workflow analysis tool of its own,
export Excel or PDF, show a currently running script, or expose raw data. For help interpreting
data Oracle points to NetSuite Customer Support.

## Verify in your account
Tile names and layout vary by APM version. Exact retention beyond 30 days. Which roles besides
Administrator can see the Profiler Details link.
