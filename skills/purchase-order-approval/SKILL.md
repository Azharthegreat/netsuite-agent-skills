---
name: purchase-order-approval
description: Explains the ways to approve NetSuite purchase orders and why they get stuck. Covers the Approval Routing feature and the employee Purchase Limit, Purchase Approver and Purchase Approval Limit fields, the Purchase Order Approval Workflow SuiteApp, custom SuiteFlow approval, SuiteApprovals rules, approval statuses, delegation, and the usual causes of a PO stuck in Pending Approval. Use when a purchase order will not approve, no approver is found, approval emails do not arrive, a PO is auto-approved when it should not be, or you must choose between routing, SuiteFlow and SuiteApprovals.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Purchase Order Approval

NetSuite has more than one way to approve a purchase order, and they do not mix. An admin turns on one, a consultant adds another, and the PO sits in Pending Approval with nobody able to act on it. Or it approves itself because the creator has no Employee Center role. This skill sorts out which mechanism is live, what it needs, and where it stalls.

## When to use
- A PO is stuck in Pending Approval or shows no next approver.
- A PO is approved automatically and should not be.
- Approvers get no email, or have no Approve and Reject buttons.
- Someone asks whether to use routing limits, the SuiteApp, SuiteFlow or SuiteApprovals.
- An approver is away and POs are queuing.

## Workflow
1. **Find which mechanism is live.** Check, in this order:
   - Setup > Accounting > Accounting Preferences, Approval Routing subtab: is Purchase Orders ticked?
   - Setup > Company > Enable Features: Approval Routing (Employees subtab), SuiteFlow (SuiteCloud subtab), Purchase Orders (Transactions subtab).
   - Customization > Scripting > Workflows: are PO Approval - Main and PO Approval - Employee Center, or a custom PO workflow, Released?
   - Is the SuiteApprovals SuiteApp installed, with a rule on the Purchase Order record?
   Name the mechanism before changing anything. See `references/mechanisms.md`.
2. **Read the PO.** Status, Approval Status, Next Approver, Approval History, creator, subsidiary, total, currency.
3. **Read the creator's employee record.** Purchase Limit, Purchase Approver, supervisor, role list (Employee Center needed for the SuiteApp path), email address.
4. **Walk the chain.** Take the PO total, converted to the employee's currency. At or under the creator's Purchase Limit: auto-approved. Over: it goes to the Purchase Approver, or the supervisor if there is no Purchase Approver. If the approver's Purchase Approval Limit is lower than the total, it goes to the next approver. Stop at the first person with no limit, no email, or no Employee Center access.
5. **Fix the data, not the workflow, first.** Most stalls are a blank limit, a missing supervisor, a missing role, or an unreleased workflow. Change workflow design only when the data is right and the behaviour is still wrong.
6. **Test.** In sandbox, create one PO under the limit, one just over, and one over the top approver's limit. Check each ends in the expected state and that emails arrive.
7. **Ask before production changes.** Releasing or unreleasing a workflow, switching the Purchase Order preference, and running Initiate Workflow mass updates all change live POs. Say so and get a yes.

## Rules
- Approval Routing is enabled at Setup > Company > Enable Features, Employees subtab, by an Administrator. It does not use SuiteFlow.
- Employee fields: Purchase Limit (what the employee can buy without approval) and Purchase Approver, and for approvers Purchase Approval Limit. If an employee has no limit, enter 0. Oracle says do not leave it blank.
- If a Purchase Approver is set, the supervisor is no longer in the chain.
- Limits are checked in the employee record's currency. Foreign currency totals are converted first.
- If nobody in the chain has enough authority, the transaction shows an alert.
- Routing needs the Employee Center. Approvers need the Employee Center role. For the hierarchy to hold, purchase requests should be entered through the Employee Center.
- With the Purchase Order preference set, basic Approval Routing is disabled for purchase requests and POs. No automatic emails, no automatic Approve and Reject buttons, no supervisor hierarchy. You must build those into the workflow.
- Turning that preference on makes unapproved and partly approved requests revert to Pending Approval. Run the Initiate Workflow mass update to restart them.
- Under SuiteFlow every PO is created Pending Approval, including drop ship and special order POs.
- The SuiteApp's PO Approval - Main workflow auto-approves requests from users who lack the Employee Center role. Both workflows must be Released.
- In SuiteApp Pending Approval the PO is locked to users. Only an administrator can edit it. Approved POs are locked against changes.
- The SuiteApp does not work together with the Custom Purchase Order Approvals feature, per Oracle.
- Mass approval: 25 transactions at a time with Approval Routing for purchase and expense transactions.
- Delegation, where the SuiteApprovals SuiteApp is in use: Human Resources tab, Approval Delegation subtab on the employee record (Delegate Approval, Delegate To, Start Date, End Date). The delegate must be in the same subsidiary and the approver's limits still apply. For the SuiteApp workflow Oracle only says a substitute approver can be built in with SuiteFlow.
- Users need only View permission on the PO to approve or reject through the Employee Center.

## Output
1. Which mechanism is live, with the setting that proves it.
2. The chain for the stuck PO: creator, limit, each approver, limit, status.
3. The one missing or wrong item, and the exact fix.
4. A test matrix for the sandbox.
5. Anything left as "verify in your account".

## Example
Request: "Orders over 5,000 sit in Pending Approval and nobody gets an email."

Answer shape: confirm whether the Purchase Order preference on the Approval Routing subtab is ticked. If it is, basic routing emails are off and the workflow must send them, so check the workflow for send-email actions and that it is Released. Then open the creator's record: Purchase Limit set (0, not blank), a Purchase Approver or supervisor, and an email address on the approver. Check the approver's Purchase Approval Limit covers the total after currency conversion, and that the approver has the Employee Center role. If the approver is away, use SuiteApprovals delegation if that SuiteApp is installed, or have an administrator reassign the Next Approver.
