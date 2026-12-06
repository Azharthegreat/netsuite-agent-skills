# Purchase order approval mechanisms

## Comparison

| Mechanism | Needs | Approval chain comes from | Notes |
|---|---|---|---|
| Approval Routing feature (standard) | Approval Routing feature. Employee Center role | Employee Purchase Limit, Purchase Approver or supervisor, Purchase Approval Limit | Approvers use Employee Center, Approve Purchase Requests link. Purchase Order preference should be clear for this path per Oracle's limits page |
| Purchase Order Approval Workflow SuiteApp | Bundle ID 239645. Features: Approval Routing, Purchase Orders, SuiteFlow. Preference: Purchase Order box on Approval Routing subtab | Same employee fields, run by two workflows | Same routing as the standard feature, but modifiable in SuiteFlow |
| Custom SuiteFlow workflow | SuiteFlow, Purchase Orders or Purchase Requests, Approval Routing (for the Purchase Limit and Purchase Approver fields), Purchase Order preference | Whatever you build | Basic routing emails and buttons are off. Build them in |
| SuiteApprovals SuiteApp | SuiteApprovals SuiteApp | Approval rules per record type, amount limits, custom approval chain, employee hierarchy | Delegation lives here |

Oracle states the standard Approval Routing page does not use SuiteFlow workflows, and that the SuiteApp does not coexist with the Custom Purchase Order Approvals feature. Do not stack mechanisms without a plan.

## Employee record fields (Oracle: Supervisors, Approvers, and Approval Limits)
- Purchase Limit: amount the employee can purchase without approval.
- Purchase Approver: person who approves the employee's purchase requests. Replaces the supervisor in the chain.
- Purchase Approval Limit: the most this person can approve when named as approver for someone.
- Limits use the employee's currency.
- Blank versus 0: Oracle's SuiteApp roles page says enter 0 for no purchase limit, do not leave it blank.

## SuiteApp states (Oracle)

PO Approval - Main
- Check User Role: creator must have Employee Center role. If yes, goes to the Employee Center workflow. If not, Exit - Non Employee Center, status Approved.

PO Approval - Employee Center
- Check Immediate Approver: no supervisor and no purchase approver, goes to Approved.
- Check User Purchase Limit: total over the limit, Pending Approval. Otherwise Approved.
- Entry: purchase approver assigned, or supervisor if none. Email to approver.
- Pending Approval: Approve and Reject enabled. PO locked to users.
- Set Next Approver: needed when the previous approver's limit is under the total. Email to next approver, back to Pending Approval.
- Approved: locked. Email to creator.
- Rejected: email to creator.

Release: Customization > Scripting > Workflows. Open the workflow, pencil icon on the Workflow subtab, Change Status (default workflow) or Release Status = Released (custom). Do both PO Approval - Main and PO Approval - Employee Center. Before running a custom workflow, set the two original workflows to Not Running.

## Statuses

| Source | Values |
|---|---|
| Standard routing PO status | Pending Supervisor Approval, Rejected By Supervisor, then the receiving and billing statuses |
| Approval Status field after the Purchase Order preference is set | Pending Approval, Approved, Rejected |
| Old to new mapping on switch | Pending Supervisor Approval to Pending Approval. Rejected by Supervisor to Rejected. Pending Receipt, Partially Received, Pending Bill, Pending Billing/Partially Received, Fully Billed, Closed to Approved |

A Next Approver field is added to POs and requests and is filled by the workflow. For multi-level loops Oracle advises a custom workflow field for the current approver's status, separate from the record's Approval Status.

## Switching from standard routing to SuiteFlow (Oracle order)
1. Build the approval workflow first.
2. Set it to Released.
3. Tick the Purchase Order preference on the Approval Routing subtab.
4. Run the Initiate Workflow mass update. Re-enter approval steps that were already given if needed.
You can later clear the preference and return to Approval Routing.

## Stuck PO diagnosis

| Symptom | Likely cause | Fix |
|---|---|---|
| Pending Approval, no Next Approver | Workflow not Released, or no supervisor or purchase approver found | Release both workflows. Set approver on creator |
| Approved instantly | Creator lacks Employee Center role (SuiteApp), or has no supervisor or approver, or total under Purchase Limit | Check role and fields. Decide whether auto-approve is acceptable |
| Stuck after one approval | Approver's Purchase Approval Limit under total and no next approver | Raise limit, or add a higher approver. Alert on transaction |
| Blank limit behaves oddly | Purchase Limit left blank | Enter 0 |
| No emails | Preference set so basic emails are off. Or approver email missing | Add send-email to workflow. Fix email addresses |
| No Approve and Reject buttons | Same preference effect, or approver not in Employee Center | Add buttons to the workflow form. Add Employee Center role |
| Cannot edit a PO in Pending Approval | SuiteApp lock | Administrator edits, or reject and resubmit |
| Old POs stuck after switching | Unapproved POs reverted to Pending Approval | Run Initiate Workflow mass update |
| Approver away | No delegate | SuiteApprovals delegation, or reassign Next Approver |
| Drop ship PO pending | SuiteFlow creates all POs Pending Approval | Approve it, or write a workflow condition for drop ship lines |
| Foreign currency PO needs more approvals than expected | Total converted into the creator's currency before limits are checked | Check the converted total |
