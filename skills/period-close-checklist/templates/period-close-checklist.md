# Month-end close runbook

Period: __________  Accounting book: __________  Subsidiaries in scope: __________
Prepared by: __________  Controller approval to close: __________ (name, date)

Fill the owner and evidence columns for your company. Tasks marked "if feature" appear only when the feature is enabled. Keep this runbook in your own records, not in the skill repository.

Process guide only. Your accountant decides what must be reviewed and what evidence is enough.

## Before you start

| # | Check | Done | Notes |
|---|---|---|---|
| 0.1 | Previous period closed (primary book) | | |
| 0.2 | Sandbox dry run done for any new feature or changed setup | | |
| 0.3 | Bank reconciliations, subledger tie-outs and accruals prepared by the finance team | | |
| 0.4 | Users who must post late are named, and who holds Override Period Restrictions | | |

## Checklist tasks (in Oracle's order)

| # | Task | Applies when | Scope | Depends on | Owner | Evidence | Done |
|---|---|---|---|---|---|---|---|
| 1 | Lock A/R | always | generic | previous period closed | | Screenshot of lock icon | |
| 2 | Lock A/P | always | generic | | | | |
| 3 | Lock Payroll | Payroll on | generic | | | | |
| 4 | Lock All | always | generic | | | | |
| 5 | Resolve Date/Period Mismatches | Inventory | generic | Lock All | | Count before and after | |
| 6 | Review Negative Inventory | Inventory | generic | 5 | | | |
| 7 | Review Inventory Cost Accounting | Inventory | generic | 6 | | | |
| 8 | Review Inventory Activity | Inventory, OneWorld | generic | 7 | | | |
| 9 | Review Custom GL Plug-ins Executions | Custom GL plug-ins, async | verify | | | | |
| 10 | Create Intercompany Adjustments | OneWorld, auto adjust on | generic | Lock All | | Journal numbers | |
| 11 | Revalue Open Foreign Currency Balances | Multiple currencies | book | 10 | | Revaluation list, one per subsidiary | |
| 12 | Recognize Revenue | ARM | verify | 11 (checklist order) | | Journal numbers | |
| 13 | Reclassify Revenue | ARM | verify | 12 | | Journal numbers | |
| 14 | Calculate Consolidated Exchange Rates | OneWorld, multiple currencies | book | 11 | | Rates table export | |
| 15 | Eliminate Intercompany Transactions | OneWorld, elimination on | book | 14, reconciliation report clean | | Intercompany Elimination report | |
| 16 | Create Period End Journals | Period End Journal Entries | book | 15 | | | |
| 17 | GL Audit Numbering | Enabled, last month of its frequency | book | Lock All | | Gapless check | |
| 18 | Close | always | book | all above in primary book | | Closed icon | |

"Depends on" for rows 9, 12 and 13 follows the checklist order. Oracle's dependency table lists the explicit chain for the other tasks. Verify in your account whether the Recognize and Reclassify tasks block anything.

## Reviews to attach (your accountant sets the list)

- Trial balance by subsidiary (and consolidated)
- Unrealized and realized gain and loss reports
- Intercompany Reconciliation and Intercompany Elimination reports
- Deferred Revenue Waterfall report saved (ARM)
- Open items: A/R and A/P aging, unapplied payments, unbilled receipts
- Inventory valuation to GL

## If a reopen is needed

| Step | Detail |
|---|---|
| Who approved | |
| Period to reopen | |
| Later closed periods that will also reopen | |
| Justification text (saved as a user note) | |
| Tasks to redo for each reopened period | |
| Revaluation rerun for every later period | |
| Re-close date | |
