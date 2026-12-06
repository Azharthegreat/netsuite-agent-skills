# Release note

Title: <what changed, in plain words>
Date prepared: <date>
Prepared by: <name>
Status: Ready for QA | Approved for production | Deployed to production | Rolled back

## Why
<The problem as users saw it, in two or three lines. Link to the ticket.>

## What changed
| Item | Type (script, object, file, setting) | Identifier | Version or commit |
|---|---|---|---|
| | | customscript_example_ue | |

Not changed: <things deliberately left alone, so reviewers know the boundary>.

## How it was tested
Account: <sandbox account>. Role: <role>. Date: <date>.
Result: <n> rows, <p> PASS, <f> FAIL, <v> Not verified. Table: <link>.
Key evidence: <links to the three most important screenshots or records>.

## Not tested
<Honest list. For example: behaviour with a second subsidiary; a real card transaction.>

## Risk and impact
<Who is affected, which records or pages, what happens if it is wrong, expected load.>

## Deployment plan
1. Preflight result: <link or summary>.
2. Window: <date and time>, requested by: <name>.
3. Deploy the exact change set above to <production account>. Approval: <name, date>.
4. Smoke checks after deploy (read-only where possible): <list from the test table>.

## Rollback
<Exact steps to restore the previous version: redeploy the previous change set, restore the
previous value of setting X, disable the deployment of script Y. Include who does it and how
long it takes.>

## After release
- Verification in production: <PASS or FAIL per smoke check, with evidence>.
- Follow-ups noticed but not done: <list, each its own ticket>.
