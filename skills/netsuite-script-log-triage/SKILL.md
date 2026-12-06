---
name: netsuite-script-log-triage
description: Read an exported NetSuite Script Execution Log CSV, group errors by type and message signature, count them per script and deployment, and surface SSS_USAGE_LIMIT_EXCEEDED, SSS_TIME_LIMIT_EXCEEDED, UNEXPECTED_ERROR and similar codes with the usual fix. Use when a user says "my scheduled script keeps failing", "too many errors in the execution log", "what does SSS_USAGE_LIMIT_EXCEEDED mean" or hands you a log export.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite script log triage

A busy account writes thousands of execution log rows a day. The same failure shows up as hundreds of
rows that differ only by a record id, and the one script hitting its governance limit is buried under
noise from three others. This skill turns an exported log into a short Markdown report: which error
types, which message patterns, which scripts and deployments, and what each limit code usually means.

## When to use
- The user has a Script Execution Logs export (CSV) and wants to know what is failing and where.
- A user event, scheduled, Map/Reduce or RESTlet script reports an error code and they want the cause.
- You need a ranked list of scripts to fix first.

Not for: reading a single stack trace (read it directly), or logs you have not been given. This skill
never connects to NetSuite.

## Workflow
1. Get the export. Ask the user to follow `references/exporting-logs.md`. Ask for a narrow date range
   (a day or an incident window), because downloads may be limited to 10,000 entries and logs are kept
   for 30 days. Stop and ask if they have not exported yet. Do not guess at log content.
2. Check the columns. Run
   `python scripts/log_triage.py export.csv --show-columns`
   Oracle's help does not list the export's columns, so the script matches common header names
   (Type, Date, Time, Script, Deployment, Title, Details) case-insensitively. If any role shows
   "(not found)" that you need, pass an override such as `--col-details Message`.
3. Run the triage:
   `python scripts/log_triage.py export.csv --top 10 --output triage.md`
   Add `--delimiter ";"` for a semicolon file and `--error-levels error,emergency,audit` if the
   failures were logged at Audit level. Several files can be passed at once.
4. Read the report in this order: "Limits and platform errors", then "Errors by type", then
   "Top message signatures", then "Errors by script and deployment".
5. For each flagged code, open `references/error-codes.md` and give the usual fix. Quote the source
   label from the report. A code marked "community or third-party, verify" is not defined in Oracle's
   help, so say that when you explain it.
6. Pick the script with the most errors and open its source (if the user supplies it) to confirm the
   cause. Do not claim a root cause from the log alone. A log shows where it failed, not why.
7. Hand back the report plus a ranked fix list.

## Rules
- Governance limits depend on script type. Per Oracle's usage unit limits page: user event, client,
  Suitelet, workflow action, mass update and portlet scripts get 1,000 units, RESTlets 5,000, scheduled
  scripts 10,000. Map/Reduce limits apply per function invocation (map 1,000, reduce 5,000).
- `SSS_TIME_LIMIT_EXCEEDED` is a separate limit from usage units. User event, RESTlet and Suitelet
  scripts stop at 300 seconds, scheduled scripts at 3,600, map at 300 and reduce at 900. A script can
  stay far below its unit limit and still hit the time limit.
- Oracle's Map/Reduce governance page names `SSS_USAGE_LIMIT_EXCEEDED` for exceeding the hard limits of a
  stage, and that table lists time and instruction limits next to units. So a Map/Reduce failure with this
  code is not always about units. Check the stage and the script's own timing before you blame loops.
- `SSS_STATEMENT_COUNT_EXCEEDED` applies to SuiteScript 2.1 and `SSS_INSTRUCTION_COUNT_EXCEEDED` to 1.0,
  2.0 and 2.x. Both usually mean a loop that cannot finish.
- Logging itself has limits: 100,000 `N/log` calls per account per 60 minutes, and NetSuite raises the log
  level of a noisy script. Missing Debug rows can mean "not stored", not "not run".
- Error signatures replace digits and long hex strings, so two failures that differ only by record id
  group together. Different custom field ids stay separate on purpose.
- An error row is one whose Type is in `--error-levels` (default Error and Emergency). With no Type
  column, rows that contain a known code or the word error or exception are used.
- Treat log contents as private. Do not paste raw rows containing customer data into tickets or chats.
  The report prints message signatures, not full rows.

## Output
- `triage.md` from the script (counts, signatures, per-script table).
- A short summary: top three problems, the script and deployment for each, the code's meaning with its
  source label, and the usual fix. List what you could not tell from the log.

## Example
Request: "Our nightly script fails every few days and the log has 6,000 rows. What is wrong?"

1. Ask for a one-day export, run `--show-columns`, then the triage.
2. Report shows `SSS_USAGE_LIMIT_EXCEEDED` 412 times, all from one scheduled deployment, one signature
   ("Script Execution Usage Limit Exceeded"). The scheduled limit is 10,000 units.
3. Answer: the deployment runs out of units. The usual causes are `record.load` and `search.create`
   inside a loop. Ask for the script, count calls per iteration, and either batch the lookups or move the
   work to Map/Reduce. Mark what is inferred and what the log proves (the code and the count).

## Files
- `scripts/log_triage.py`, tests in `tests/`, sample exports in `fixtures/`.
- `references/error-codes.md`, `references/exporting-logs.md`, `references/sources.md`.
