---
name: expense-reports
description: Walks an admin or consultant through NetSuite expense reports end to end: enabling Expense Reports and Approval Routing, expense categories and their expense accounts, employee Expense Limit and Expense Approval Limit, supervisor and accounting approval, advances, corporate card imports, multi-currency reports, and paying the bill that approval creates. Use when an expense report is stuck at Pending Accounting Approval, routes to the wrong approver, shows an alert that nobody has enough authority, posts to the wrong period or account, or an employee asks how to get reimbursed.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite Expense Reports

Expense reports break at the seams between setup records. The category points at the wrong account. The approver's Expense Approval Limit is lower than the report. Two payable accounts exist and nobody set a default. An employee has no foreign currency on their record. This skill covers the setup, the approval path, and the payment step, and gives a checklist for the "why is this report stuck" question. It is a process guide, not accounting advice. Ask your accountant before changing advance or payable account preferences.

## When to use
- Setting up Expense Reports for the first time, or adding Approval Routing to an account that runs without it.
- A report sits at Pending Accounting Approval, or an approver cannot see it.
- A report shows an alert that no one has enough approval authority.
- Foreign currency lines, corporate card charges or advances behave unexpectedly.
- Someone asks how an approved report gets paid.

## Workflow
1. **Check the features.** Setup > Company > Enable Features, Employees subtab: Expense Reports, and Approval Routing if you want limit-based routing. Enabling Expense Reports creates system accounts for Unapproved Expense Reports, Advances Paid and Accounts Payable. Read `references/setup-checklist.md` for the full order.
2. **Check the expense categories.** Setup > Accounting > Expense Categories. Each category links to one Expense Account and the line posts there. In OneWorld the category is available only to the subsidiaries of its linked account. Do not put a personal corporate card category on an ordinary expense account (see Rules).
3. **Check the employee record.** Four fields drive approval: Supervisor, Expense Limit, Expense Approver, Expense Approval Limit. Read `references/approval-routing.md` before changing any of them.
4. **Trace the report.** Open the report and note the amount, currency, status and who the system expects to approve. Compare the amount with the employee's Expense Limit, then with the approver's Expense Approval Limit. Limits are checked in the employee's currency.
5. **Check accounting approval.** The approving role needs the Expense Report permission at Edit or Full, and the Restrict Time and Expense preference must be False. With more than one payable account and no default, the Account field must be set on the report by hand.
6. **Check the posting.** Before accounting approval the report has no accounting impact. Use Actions > GL Impact to preview. After approval a bill is created, and the report posts to the earliest open period, which can differ from the report date.
7. **Pay it.** Payment is a bill payment through Transactions > Payables > Pay Bills (the payroll page shortens this to Transactions > Pay Bills), or through payroll if you run SuitePeople U.S. Payroll with Pay Expenses on Paychecks. See `references/payment-and-advances.md`.
8. **Report.** Hand back the cause, the one record to change, and what you could not confirm. Ask before editing employee records or preferences in production, and try the change in sandbox first.

## Rules
- **No Approval Routing:** a report goes to the employee's immediate supervisor, then to accounting.
- **With Approval Routing:** a report at or under the employee's Expense Limit is approved automatically. Over the limit it follows the routing process to a supervisor or approver whose Expense Approval Limit covers the amount.
- If an Expense Approver is set, the Supervisor is no longer part of the approval hierarchy for that employee.
- If no one in the chain has enough authority, an alert shows on the transaction.
- When the approval hierarchy changes, unapproved reports are reset and restart approval. Warn people before changing a supervisor.
- The Approval Routing preference for purchase orders does not affect expense approval.
- A supervisor approves from the Employee Center, which needs the Employee Center role on their employee record. In OneWorld, role-level subsidiary restrictions do not apply to approval queues.
- Automatically Notify Supervisor (Setup > Accounting > Preferences > Accounting Preferences, Time & Expenses subtab) emails approvers. It needs Expense Reports enabled.
- Totals sit in a non-posting unapproved account until accounting approves. Approval creates the bill.
- A rejected report goes back to the employee to edit. The immediate supervisor then resubmits it before it routes to accounting again.
- Multi-currency needs the Multiple Currencies feature and each employee's currencies on the record (Human Resources > Expense Report Currencies, plus a Default Currency). Changing the currency on a new report after lines exist does not update those lines. Update them by hand.
- A category with Rate is Required uses Quantity and Rate to calculate the amount, so Foreign Amount cannot be keyed by hand on that line.
- Displayed foreign exchange rates and converted amounts are estimates. Reimbursement uses rates at the time of reimbursement.
- A Personal Corporate Card Expense category can only use other asset accounts, and the field is disabled unless the expanded account list preference is on.
- Corporate card charges: only imported expenses with status Ready can be added to a new report. Matching an unmatched charge to an employee is an administrator task on the Imported Employee Expenses list.
- Records created by CSV import, script, web service or RESTlet are not routed by the SuiteApprovals workflow. If you use SuiteApprovals instead of Approval Routing, expect this.
- Do not change Default Advance to Apply Account for Expense Reports without your accountant. Oracle warns it can leave the general ledger out of balance.

## Output
1. A diagnosis in one paragraph: which record, which field, which limit or permission.
2. The change to make, with the menu path, and whether it needs sandbox first.
3. A short test: one report under the limit, one over, one in foreign currency if relevant.
4. A line for anything marked "verify in your account".

## Example
Request: "Every report over 500 sits at the supervisor and never reaches accounting."

Answer shape: check the supervisor's Expense Approval Limit and currency on their employee record. If the limit is below the report amount in the employee's currency, the report moves up to the next level, so check that the next level exists and has a limit that covers it. If no one has enough authority an alert shows on the report. Fix the limit or set an Expense Approver who has one, then re-submit. Test with a copy of one report in sandbox. Note that changing the supervisor resets unapproved reports.
