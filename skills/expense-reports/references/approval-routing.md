# Expense approval routing

From Oracle's pages on supervisors, approvers and approval limits, and on approving an expense report.

## Employee record fields

| Field | Meaning (Oracle) |
|---|---|
| Supervisor | The employee's direct supervisor |
| Expense Limit | Amount the employee can expense without supervisor or approver approval |
| Expense Approver | Person who approves the employee's reports. If blank, the supervisor approves. If set, the supervisor is no longer in the approval hierarchy |
| Expense Approval Limit | Maximum amount this person can approve on an expense report when named as an approver for someone else |

Where these live on the employee record: the Help Center page that defines them does not give a tab name. Look under the Human Resources area of the employee record and verify in your account.

## Decision path

```
Report submitted
  |
  v
Amount <= employee Expense Limit ?  --yes--> approved automatically
  |no
  v
Expense Approver set ?  --yes--> that person is asked
  |no                              (supervisor skipped)
  v
Supervisor is asked
  |
  v
Approver's Expense Approval Limit >= amount ?  --yes--> approved at this level
  |no
  v
Next management level is asked, repeat until someone has enough authority
  |
  v
Nobody has enough authority --> alert shown on the transaction
```

Oracle states the escalation goes to the next management level. The pages do not say exactly how the next approver is chosen when an Expense Approver is set and also too low. Verify in your account with a test report.

## Currency

Employee and approval limits are enforced in the currency on the employee record. A foreign currency total is converted to the employee's currency before the limits are checked.

## Without Approval Routing

Each report routes to the employee's immediate supervisor, then to accounting. No limit logic applies.

## Changing the hierarchy

If the approval hierarchy changes, unapproved expense reports are reset and restart approval. A new supervisor reroutes open reports.

## Who can approve in the UI

- A supervisor or approver with the Employee Center role approves from the Employee Center: Transactions > Employees > Enter Expense Reports > List, then the Approve button on a report from a direct report.
- Accounting approval: Transactions > Employees > Enter Expense Reports, then More > Approve Expense Reports, or edit a report with status Pending Accounting Approval and check Accounting Approval.
- The accounting role needs one of the listed centers, the Expense Report permission at Edit or Full, and the Restrict Time and Expense preference set to False.

## Custom and SuiteApprovals alternatives

- Oracle documents custom workflow-based approval for expense reports ("Using Custom Workflow-Based Approvals for Expense Reports"). Steps then depend on how the workflow is built.
- SuiteApprovals lists Expense Report among supported record types. Records created by CSV import, script, web service or RESTlet are not routed. A report is rejected when no one in the approval hierarchy has a sufficient limit. SuiteApprovals is a SuiteApp, so confirm it is installed before assuming this behaviour.
