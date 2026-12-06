# Refunds, reversal and reporting for vendor prepayments

## What Oracle documents

| Task | Documented path |
|---|---|
| Fix the amount applied to a bill | Edit the Vendor Prepayment Application. Reducing it reopens the bill |
| Fix the prepayment amount | Edit the prepayment, only in Paid status |
| Remove a prepayment | Delete, only in Paid status, applications deleted first |
| Reverse a posted prepayment | Void: Transactions > Payables > Approve Vendor Prepayments > View > Void, then the Voiding Journal page (date, posting period, memo) |
| List prepayments | Transactions > Payables > Enter Vendor Prepayment > List. Filters: Type, Status |

Statuses Oracle names on the list page: Paid (default after entry, nothing applied), Partially Applied, Fully Applied. Approval Status on the form: Pending Approval, Approved, Rejected.

## Refunds from the vendor

The Oracle pages read for this skill do not document a refund transaction for a prepayment when the vendor returns unapplied money. They cover voiding and deleting only.

Unofficial and unverified: NetSuite Community posts report that there is no native refund transaction against a vendor prepayment, and that people use a manual journal entry, which does not update the prepayment's applied or unapplied status. Treat that as a lead, not a fact. Confirm with your NetSuite support contact or in a sandbox.

If the money came back:
1. Find the unapplied balance on the prepayment.
2. If the vendor cancelled the whole deposit and nothing is applied, void or delete the prepayment per the table above. Which is right depends on whether the original payment cleared the bank. Ask the accountant.
3. If only part came back, do not improvise a journal on the prepayment account. Get an accountant's decision on the entry, and record the reason on the memo.
4. Any journal entry that credits the prepayment account will not close the prepayment record. Say so in the handoff.

This is a process guide, not accounting advice.

## Reporting

Oracle's pages used name no dedicated vendor prepayment report. Practical options, all to be built and checked in your account:
- The Enter Vendor Prepayment list, filtered by Status (Paid, Partially Applied) for open balances.
- A transaction saved search on the Vendor Prepayment record type for payee, amount, PO and status. Verify the record type name and the available columns in your account.
- The GL balance of the prepayment account against the sum of open prepayments, to catch manual journals posted to it.
- The PO Related Records and Receipts & Bills subtabs, where Auto-Apply activity shows.
- System Information subtab on the application, which shows system account activity when Auto-Apply ran.

## Setup tasks Oracle lists, not read in detail
- Configuring a default vendor prepayment account (the Prepayment Account on the form fills from the payee and cannot be changed on the entry page).
- Vendor prepayment approvals.
- Printing and customising vendor prepayment vouchers.
- Disabling the Vendor Prepayments feature.
- Editing a vendor bill after the prepayment application.

## Checks before closing a period
- Prepayments in Pending Approval do not apply. Approve or reject them.
- Bills on Payment Hold are hidden from applications.
- Partially Applied balances that should be fully applied.
- Residual small balances. Community posts say there is no write-off function on the prepayment. Unverified.
