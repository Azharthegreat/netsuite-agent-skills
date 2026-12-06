# Triage output: script did not fire

Script: customscript_example_ue (deployment customdeploy_example_ue)
Record type: <record type>
Failing path: <UI | inline edit | CSV | SOAP | REST | scheduled | other>
Failing user and role: <role>
Time of last failing attempt: <timestamp, account time zone>

| # | Check | Where to look | Evidence | Result | Fix |
|---|---|---|---|---|---|
| 1 | Script file, `@NScriptType`, returned entry points | Script record, file | | | |
| 2 | Deployment exists and Deployed is ticked | Script Deployments | | | |
| 3 | Status (Testing or Released) | Deployment | | | |
| 4 | Audience includes the failing role | Deployment, Audience subtab | | | |
| 5 | Applies To is the right record type | Deployment | | | |
| 6 | Event Type on the deployment | Deployment | | | |
| 7 | Execution Context includes the failing path | Deployment, Context Filtering | | | |
| 8 | Localization Context includes the record's country | Deployment, Context Filtering | | | |
| 9 | Save path preference (CSV, SOAP) | CSV import step, SOAP preferences | | | |
| 10 | Code guards (type, role, context checks) | Script file | | | |
| 11 | Other deployments or earlier errors on the record | Scripted Records page, Execution Log | | | |
| 12 | Log Level and Execution Log entry for the failing save | Deployment, Execution Log | | | |
| 13 | Probe result (executionContext, eventType) | Execution Log | | | |

Result values: PASS, FAIL, NOT CHECKED.

Root cause: <one sentence>
Smallest fix: <one change>
Needs approval before changing: <yes or no, which setting>
Not verified: <list>
