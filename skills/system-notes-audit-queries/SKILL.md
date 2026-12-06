---
name: system-notes-audit-queries
description: Answers "who changed what, when, and how" in NetSuite using System Notes: the record System Notes subtab, the audit trail, a System Note saved search, SuiteQL on the systemnote table, the Deleted Record search, and the Login Audit Trail. Covers old and new value, context (UI, script, web services), permissions, retention and what is not logged. Use when a field value changed and nobody knows why, an auditor asks for a change history, a script is suspected of overwriting data, or someone asks how long System Notes are kept.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# System Notes Audit Queries

A price changed, a status flipped back, a customer's credit hold disappeared. NetSuite usually knows who and when, but the answer is spread across five places with different permissions, and the most useful one (a query over every System Note) is the easiest to run in a way that is slow or silently shows only your own changes. This skill picks the right tool for the question, scopes the query, and says what the evidence cannot show.

## When to use
- A value changed and the user needs the person, the role, the time, and whether it came from the UI, an import, a script or an integration.
- An audit request needs a change history for a set of records or a user.
- A script or integration is suspected of overwriting data.
- Someone asks who logged in, from where, or who ran or exported a saved search.
- Someone asks what happens to history when a record is deleted.

## Workflow
1. **Write the question as record, field, window, actor.** Which record type and internal ID (or set), which field, which date window, which user or "anyone". A window is mandatory. Oracle's SuiteQL guidance advises against System Notes queries without a date filter.
2. **Pick the tool** with `references/which-tool.md`. One record, a few fields: the System Notes subtab on the record. Many records of one type: an advanced or saved search with System Notes fields joined in, or the audit trail link at the top of the list page. Everything across types, with filters: a System Note search or a SuiteQL query on `systemnote`. Transactions: the Transaction Audit Trail. Deleted records: the Deleted Record search. Logins: the Login Audit Trail.
3. **Check the permission before blaming the data.** Viewing a record's notes needs access to the record plus the Notes Tab permission (Oracle). Querying all notes through the analytics data source needs the Administrator role or the System Notes for Analytics and REST permission, otherwise you see only your own changes. Non-administrators see only notes they authored in the UI and in scripting, per the System Note record page. The pages overlap awkwardly, so test with the exact role. If a role returns nothing, say which role you used.
4. **Build the query** from `templates/systemnote-queries.sql`. Use bound parameters, a date window and a record type filter. Resolve ids with `BUILTIN.DF` only in the SELECT list, not in filters.
5. **Read the rows.** `oldvalue` and `newvalue` are text. The `context` column says how the change was made. Oracle's pages do not list the context values. A third-party article saw UIF, RST, SCH, SLT and UES for UI, RESTlet, scheduled script, Suitelet and user event. Treat those as likely, and confirm by looking up the id in your account.
6. **Interpret script-driven changes carefully.** The Name and Role columns on a script change show who or what the note is attributed to, and the Context column shows it was not the UI. Oracle's pages read do not say which user a scheduled or Map/Reduce change is attributed to, and a System Note has no field for the script's name (verify in your account with a test script in sandbox). To find the script, match the timestamp and record to the Execution Log (see `netsuite-script-log-triage`), the deployment list for the record type, and any workflow on it.
7. **Account for the gaps.** Classic System Notes are removed when the record is deleted. System Notes v2 (supported record types) are kept and show a Delete action. The deletion log is partial. No retention period is stated in Oracle's pages read.
8. **Report the evidence and its limits.** Name what each row proves (a value changed by user X, role Y, context Z at time T) and what it does not (why, or which script).

## Rules
- A System Note cannot be edited by any user, script or app (Oracle).
- Classic System Notes for existing records are never deleted automatically, and are removed only when the record is deleted. System Notes v2 are never deleted.
- Filtering a System Notes field with Type = Change also returns Set and Unset, because NetSuite treats all three as changes. For exactly Change use the text formula `is change: {systemnotes.type}` (Oracle).
- Searching System Notes needs View permission, and only an administrator or a user with the Notes Tab permission can use the System Notes search (Oracle).
- `recordid` is the record's internal ID, and the same number can exist for several record types. Always filter on the record type too.
- The `systemnote` table's fields in Oracle's System Note dataset are Context, Field, Line ID, Name, New Value, Old Value, Record, Record ID, Record Type, Role, Line Transaction ID and Type. Oracle's SuiteQL column names are not listed on the pages read. Third-party sources list `date`, `role`, `oldvalue`, `newvalue`, `record`, `recordid`, `field`, `recordtypeid`, `name`, `context`, `type`. Confirm the names in the Records Catalog before use.
- `name` holds the employee's internal ID, not a name, in third-party examples. Use `BUILTIN.DF(name)` to read it.
- For Line Transaction ID, Oracle says to use a formula field `{linetransactionid#raw}` in a workbook for an accurate value.
- Running or exporting a saved search creates no System Note. NetSuite instead keeps a log of who ran or exported each saved search in the past 60 days (Oracle).
- The Login Audit Trail records the IP at the start of a session only. A VPN started mid-session is not captured. Logouts create an entry only when the user logs out, not on timeout.
- Configuration changes with financial impact (Company Information, General Preferences, Enable Features, Accounting Lists, Tax Setup) are logged too. Find them with a saved search on Record Type "Enable Features" for feature changes (Oracle).
- Reading history is a read only task. Do not edit records or scripts while investigating without asking.

## Output
1. The answer in one sentence: who, what, from what value to what value, when, role, context.
2. The query or UI path used, with the filters and the role used to run it.
3. The raw rows relevant to the answer (placeholders for real names in anything shared).
4. What the evidence does not prove, and the next place to look (Execution Log, deployment, workflow, integration).
5. A line for anything not verified.

## Example
Request: "The credit limit on customer 123 was cleared last Tuesday. Who did it?"

Answer shape: open the customer's System Notes subtab and filter Field to Credit Limit. If it shows nothing, check the role (Notes Tab permission) and run the SuiteQL query for record type customer, record id 123, and a window around Tuesday, using a role with the System Notes for Analytics and REST permission. The row shows old value, new value, user, role and context. If the context is not the UI, list scripts deployed on customer records and check the Execution Log for that time. Say clearly that a System Note does not give the script's name, so the script is found by matching time and record to the Execution Log and the deployments.
