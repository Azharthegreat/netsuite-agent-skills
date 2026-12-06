---
name: vendor-prepayments
description: Explains the NetSuite Vendor Prepayments feature. Covers enabling it, entering a prepayment from a purchase order or stand-alone, Auto-Apply, manual Vendor Prepayment Application, approval, editing, deleting and voiding, GL impact, listing prepayments, and what Oracle does and does not document about refunds. Use when a vendor needs a deposit before delivery, a prepayment will not apply to a bill, Auto-Apply did nothing, a balance sits on the prepayment account, or a vendor returns money.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Vendor Prepayments

The vendor wants a deposit before shipping. Someone pays it with a check or a journal entry, the PO is billed two months later, and the deposit sits on the balance sheet while the full bill is paid again. The Vendor Prepayments feature records the deposit against the vendor, optionally against a PO, and applies it to bills. It only works if the link to the PO, the Auto-Apply preference and the bill entry route line up.

## When to use
- A vendor asks for a deposit or advance on a PO.
- Auto-Apply did not apply the prepayment to the bill.
- The Apply button is missing.
- A prepayment balance is stuck, partially applied, or the wrong amount.
- A prepayment needs editing, deleting or voiding.
- Money came back from the vendor.

## Workflow
1. **Check the feature.** Setup > Company > Setup Tasks > Enable Features, Accounting subtab. A/P must be ticked under Basic Features. Tick Vendor Prepayments under Advanced Features.
2. **Check the permissions.** Vendor Prepayment and Vendor Prepayment Application, Transactions permissions. A/P Clerk has Edit by default. Auto-Apply runs as the system account and needs no user permission.
3. **Check the preference.** Setup > Accounting > Accounting Preferences, Accounts Payable section: Auto-Apply Vendor Prepayments (on by default). If approvals are wanted, tick Vendor Prepayments on the Approval Routing subtab.
4. **Decide the type.**
   - PO-associated: enter from the saved PO with the Enter Prepayment button, or pick the PO on the prepayment form. Auto-Apply can apply it to the PO's bills.
   - Stand-alone: Transactions > Payables > Enter Vendor Prepayment with no PO. Always applied by hand.
5. **Enter it.** Transactions > Payables > Enter Vendor Prepayment. Payee, bank or credit card Account (its currency must match), Payment Amount. From a PO, payee, PO, amount, currency and subsidiary fill in. The amount defaults to the full PO total, even if the PO was partly paid, so check it.
6. **Apply it.**
   - Auto-Apply: needs the PO and the bill created by the Bill button on the PO or Bill Purchase Orders. Not Enter Bills.
   - Manual: open the prepayment, click Apply, tick bills on the Bills subtab, enter Payment amounts. Needs at least one bill.
7. **Pay the rest of the bill.** The application lowers what you owe. If it does not cover the bill, the bill still needs a payment.
8. **Verify.** Prepayment list status, the bill status, the PO Related Records tab, and the GL impact on both transactions.
9. **Ask before editing, deleting or voiding.** These change posted transactions. Prefer sandbox, state the impact first, and use the least destructive step.

## Rules
- GL, prepayment: credit the bank or credit card account, debit the prepayment account. It posts to the GL without touching Accounts Payable.
- GL, application: credit the prepayment account, offsetting Accounts Payable.
- Bills offered for application match the prepayment's payee, subsidiary and currency, and the Accounts Payable account chosen on the application. Only open bills. Bills on Payment Hold or Pending Approval do not appear. Installment bills cannot take a prepayment.
- Auto-Apply conditions together: PO associated with the prepayment, bill created from the PO via the Bill button or Bill Purchase Orders, PO status Pending Receipt, Pending Bill, Partially Received or Pending Billing/Partially Received, prepayment status Paid or Partially Applied, bill Open.
- With several prepayments on one PO, Auto-Apply works from oldest to newest, applying the maximum each time, and creates one application per prepayment.
- Auto-Apply may take several seconds and runs periodically for new eligible bills.
- The Auto Apply button on the manual application page is not the Auto-Apply preference. Switching off one does not switch off the other.
- Stand-alone prepayments cannot be auto-applied. With the preference off, nothing is.
- With approval required, only Approved prepayments can be applied. Status Pending Approval or Rejected blocks it. Posting period is set on approval.
- The feature does not consider vendor discounts.
- Edit the payment amount only when status is Paid. Delete only when status is Paid. Delete dependent applications first.
- Deleting a prepayment application restores the Accounts Payable balance and removes its posting. Deleting a prepayment restores the prepayment account balance. Closed periods block deletion. Delete is recorded in the audit trail.
- Reducing the amount on an application reopens the bill, and a full application sets the bill to Paid in Full.
- Void: the Void button shows on a paid prepayment for users with edit permission, via Transactions > Payables > Approve Vendor Prepayments > View. If approval is on, it must be approved first. Oracle does not say what voiding does to applications or what the voiding journal posts, so test it.
- Multi-Book Accounting: prepayments are book-generic and shared across all books.
- After fully applying, do not change the prepayment's status, because money movement may be in process (Oracle).
- Refunds: see `references/refunds-and-reporting.md`.

## Output
1. The prepayment's type, status, applied and unapplied amounts.
2. Why Auto-Apply or manual apply did or did not work, against the conditions above.
3. The journal lines the next step will post.
4. The steps to fix it, with the destructive ones marked.
5. Anything left as "verify in your account".

## Example
Request: "We prepaid 18,000 against a 75,000 PO. The bill came in and the prepayment is still unapplied."

Answer shape: ask how the bill was created. If it was entered from Transactions > Payables > Enter Bills, Auto-Apply cannot work because it needs the PO link. Check the prepayment is tied to the PO, its status is Paid, the bill is Open and not on Payment Hold, and the Auto-Apply Vendor Prepayments preference is on. If the conditions cannot be met, open the prepayment, click Apply, choose the bill and apply 18,000 manually. Then pay the balance of the bill. Test in sandbox first and confirm the GL impact on the application.
