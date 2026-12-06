# Common FAM issues

Items marked "Oracle FAQ" come from the FAM FAQ. Others are from the topic pages cited. "Community" items are forum advice: verify first.

| Symptom | Likely cause | What to do |
|---|---|---|
| Bill missing from proposals | Outside the date range, wrong subsidiary or Include Children off, asset type not in list, not posted to a fixed asset GL account, not approved while Propose Approved Transactions Only is on, or another scheduled script still running (Oracle FAQ) | Check each, wait for running scripts, run Propose New Assets again. Transfers across asset types are no longer captured by proposals |
| Propose New Assets seems to do nothing | It starts a scheduled script that goes to the queue (Oracle FAQ) | Watch Process Status |
| Depreciation did not post for some assets | Depreciation Active is off or set to On Project Completion, asset type or subsidiary not selected, date outside any period, zero depreciation, asset stuck in an earlier process (community suggests Depreciation Active and stuck processes) | Check the asset, the run filters and the stage details |
| No journal but Completed | Depreciation was zero, or stage 2 was Not Required, or a custom journal is waiting for Approved | Open Details, check Journal Types |
| Journals waiting | Require Approvals on Journal Entries is on and the user cannot approve | An administrator approves |
| Process stuck In Progress | A script failed mid-run (Oracle FAQ suggests setting the Process Instance List entry to Inactive) | Check Script Deployment Status, then set inactive with the user's yes. Do not start another run meanwhile |
| Bundle upgrade fails | A background process is In Progress (Oracle FAQ). NetSuite retries within 24 hours | Wait for depreciation or reports to finish, set stuck entries Inactive, or ask Customer Support to upgrade |
| No depreciation methods after install | Another bundle re-bundled FAM objects (Oracle FAQ) | Remove those objects from the other bundle, uninstall and reinstall FAM |
| "You have not granted access to the bundle" in sandbox | Bundle not shared to sandbox (Oracle FAQ) | Customer Support submits a Bundle Provisioning Request |
| Wrong data with a fiscal calendar | Multiple Calendar is not supported | Use the standard calendar for FAM |
| CSV-imported assets have no scripts run | Run Server Scripts on CSV Import and Run Server SuiteScript and Trigger Workflows are off | Turn both on before the import |
| Lifetime wrong after CSV | The SuiteApp cannot recalculate Asset Lifetime when Depreciation End Date is changed by CSV or script | Import lifetime and start date, not end date |
| Disposal invoice uses an unexpected form | Custom invoice forms cannot be selected per disposal (Oracle FAQ) | Set the preferred form id in System Setup |
| Depreciation spans subsidiaries and times out | Cross-subsidiary processing can time out scripts (Oracle FAQ). Multiple Queue needs SuiteCloud Plus | Run by subsidiary |
| Assets created by hand or CSV not on the ledger | They are not posted automatically | Create the journals manually, with the accountant |

Before any repair that changes data: tell the user which records change, take a sandbox rehearsal, and wait for a yes.
