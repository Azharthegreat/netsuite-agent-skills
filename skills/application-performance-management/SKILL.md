---
name: application-performance-management
description: Use NetSuite's Application Performance Management (APM) SuiteApp to find slow scripts, workflows, saved searches and integrations. Covers the Performance Health Dashboard, Page Time Summary and Details, SuiteScript Analysis, Search Performance Analysis, Concurrency Monitor and Profiler Details, and what each can and cannot tell you. Use when someone says "record save is slow", "which script is slow", "page takes 20 seconds to load", "APM", "performance health dashboard", "concurrency errors", "saved search timing out", or "SSS_TIME_LIMIT_EXCEEDED".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite Application Performance Management (APM)

"The record is slow" is a complaint, not a diagnosis. Users feel it on Save, but the time may be
a user event script, a workflow, a client script on load, a saved search behind a portlet or an
integration holding concurrency slots. APM is the Oracle tool that puts numbers on each of those,
and it only works if you read it in the right order and know what it does not log.

**APM is a SuiteApp**, not a core feature. Everything in this skill that opens a page under
Customization > Performance depends on it being installed. Statements about APM behaviour are marked
(SuiteApp).

## When to use
- Users report slow saves, slow page loads or timeouts.
- A script fails with a time limit error and you need to know how long it really runs.
- An integration gets concurrency errors.
- A saved search, portlet or dashboard is slow.
- You need evidence before changing a script, or proof that a change helped.

## Workflow
Reading APM changes nothing in the account. Installing the SuiteApp, granting roles on APM Setup,
and any script change that follows stop for the user's yes. Work in a sandbox when you change code.

1. **Confirm APM is installed and current.** Look for Customization > Performance. Oracle states
   installs from the old Search & Install Bundles route (bundle id 67350) stopped working on 7 March
   2023; install version 2.0.0 or later from the SuiteApp Marketplace. APM is free and updates
   itself in production, but Sandbox and Release Preview need manual updates (minimum 2.1.6).
   (SuiteApp)
2. **Confirm access.** Administrators have access by default. Other roles and employees are added
   on Customization > Performance > APM Setup (Roles and Employees subtabs). (SuiteApp)
3. **State the symptom precisely.** Which record type, which operation (view, edit, save), which
   time window, which users. APM keeps about 30 days, and only logs scripts that have finished and
   that ran long enough to matter.
4. **Start broad.** Open the **Performance Health Dashboard**. Tiles cover record pages, scripts,
   saved searches, integrations and processors. Click the tile and read the table: Issue, Value,
   Investigate link, Snooze. Issue types are listed in `references/reading-apm.md`.
5. **Narrow by symptom** using the route in the table below.
6. **Open one slow instance** and read the breakdown: scripts, workflows, client phases (Header,
   Render, Init). Click a script name to reach SuiteScript Analysis, then View Logs for individual
   runs (Date, Context, Total Time, Usage Count, URL Requests, Search Calls, Record Operations,
   Includes Errors).
7. **Go deeper only when needed.** Profiler Details gives the timing breakdown of one operation.
   It is reached from links on Page Time Summary, Page Time Details, SuiteScript Analysis, SOAP
   Web Services Analysis and Search Performance Details.
8. **Form a hypothesis and say what APM cannot prove.** APM does not show whether a script is slow
   because of a slow search, or which part of a script is slow (Oracle lists both as not available).
   Cross-check with the Script Execution Log and your code.
9. **Change one thing, then compare** the same record type and operation for a comparable period.
   Report numbers before and after, not impressions.

| Symptom | First page | Then |
|---|---|---|
| Record save or load is slow | Record Pages Monitor, click a data point | Page Time Summary, then Page Time Details, then SuiteScript Analysis |
| One script looks slow or errors | SuiteScript Analysis (filter by Type and Name) | View Logs, Profiler Details |
| Portlet or search is slow | Search Performance Analysis, click the tile | Search Performance Details, Saved Search Logs |
| Integration errors or concurrency rejections | Concurrency Monitor | Concurrency Details dashboard; compare Peak Concurrency to the limit |
| Scheduled or Map/Reduce jobs wait | SuiteCloud Processors Monitor | SuiteCloud Processor Job Details |
| SOAP or REST integration is slow | SOAP or REST Web Services Analysis | Profiler Details (SOAP) |

## Rules
- APM logs a script only after it finishes. It cannot show a script that is running now.
- SuiteScript Analysis does not track every script. For client scripts only Total Time is
  meaningful; usage, URL, search and record counts show a dash.
- Workflow time appears in Page Time Summary, not in SuiteScript Analysis.
- Total Time is the median when a script ran several times in the window. Use View Logs to see the
  slow individual runs; a good median can hide a bad tail.
- Page Time Summary logs UI changes only. Scripts triggered by an import, a web service or a
  scheduled script do not appear there.
- The Concurrency Monitor peak is an estimate. The Concurrency Details dashboard has the exact
  figure.
- After a move to the Oracle Cloud Infrastructure data center, logs do not carry over: for the
  first 29 days values reflect only new data.
- Each account performs differently. Do not compare a script's time between production and a
  sandbox as proof of anything.
- Exports are CSV only, up to 10,000 rows. Raw data is not available.
- Performance health thresholds are mostly not published numerically. Do not invent a "good" time
  for a page. Oracle's script guidance targets are: user events under 5 seconds, Suitelets and
  Portlets under 10 seconds, scheduled scripts under 5 minutes.
- Script time limits are per type (for example 300 seconds for user event and client scripts) and
  breaching one throws SSS_TIME_LIMIT_EXCEEDED. See `references/reading-apm.md`.
- Free APM does not cover SuiteCommerce web store performance; Oracle points to the separate
  SuiteCommerce APM and SuiteCommerce InStore APM SuiteApps. (SuiteApp)

## Output
- The route taken: pages opened, filters, date range.
- A finding table: record or script, operation, median and worst Total Time, count of runs,
  Includes Errors, what drives the time (searches, record operations, URL calls) and evidence.
- What APM could not show and the next check (code review, Script Execution Log, search tuning).
- If a change is proposed: the before measurement and the exact comparison to make after.

## Example
Request: "Sales order save takes 15 seconds since last month."

Answer shape: Record Pages Monitor shows sales order Save median above the others; click the point
to Page Time Summary; the instance breakdown shows two user event scripts and one workflow. In
SuiteScript Analysis, script A has a median of 9 seconds and View Logs shows high Search Calls and
Record Operations. APM cannot say which search; review the script's `search.run` loops against the
Optimizing SuiteScript Performance guidance (combine searches, avoid load and save in
beforeSubmit). Not verified: network time and client-side time. Ask before editing the script;
re-measure the same operation after.
