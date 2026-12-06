---
name: vendor-bill-matching
description: Explains how NetSuite matches vendor bills to purchase orders and item receipts. Covers two-way and three-way matching in NetSuite terms, Advanced Receiving, the Bill Purchase Orders page, the Match Bill to Receipt option, variance accounts on items, the Post Vendor Bill Variances page, the Bill Variance Status column, and the 3 Way Match Vendor Bill Approval workflow with its tolerance and difference limits. Use when a bill does not match its PO or receipt, Accrued Purchases will not clear, variance journals will not post, or a bill is routed for approval for a small difference.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Vendor Bill Matching

The PO says 100 at 5.00, the receipt says 98, and the bill says 105 at 6.00. Money is now sitting in Accrued Purchases, nobody can say who is right, and the month closes in two days. NetSuite has two separate tools for this: variance journals that clear the accrual, and an approval workflow that stops a mismatched bill from being paid. They are not the same thing and they need different setup.

## When to use
- A bill differs from its PO or receipt in quantity, price or exchange rate.
- Accrued Purchases keeps a balance after bills are entered.
- Post Vendor Bill Variances shows nothing, or posts to the wrong account.
- A bill is routed for approval over a difference inside the tolerance.
- Someone asks how to set a match tolerance.

## Workflow
1. **Name the match you need.** Oracle does not define "two-way" and "three-way" in the core purchasing pages. In NetSuite terms: a bill from a PO without comparing the receipt is a PO-and-bill match. Matching bill lines to item receipts (Match Bill to Receipt, or the 3 Way Match workflow) is the three-way match. Say which one the user wants.
2. **Check the receiving model.** With Advanced Receiving off, receiving and billing happen together and there is no separate receipt to match. Variance posting to variance accounts needs Advanced Receiving (Setup > Company > Enable Features, Transactions subtab).
3. **Check the item records.** Variance accounts: Exchange Rate Variances, Bill Quantity Variances, Bill Price Variances. Same account in all three gives one combined variance. Match Bill to Receipt default box (off by default).
4. **Check the PO lines.** Match Bill to Receipt is ticked per line, defaulting from the item. Never tick it on drop ship lines.
5. **Bill the PO.** Transactions > Payables > Bill Purchase Orders (one vendor at a time). If Match Bill to Receipt is set, choose receipts in the Receipts column. Linking the bill to its receipts matters, because variances are computed from the link.
6. **Post variances.** Transactions > Payables > Post Vendor Bill Variances. Transaction Type Bill for lines with Match Bill to Receipt ticked. Transaction Type Purchase Order for the others, after the PO is fully received and billed, or the open lines are closed. Open posting period, A/P not locked.
7. **Approval stage (optional).** For approvals on discrepancies, install the NetSuite Approvals Workflow SuiteApp, set tolerance and difference limits, disable conflicting exceptions, release the workflow. See `references/three-way-match-workflow.md`.
8. **Verify.** Add the Bill Variance Status column to the bill form (No Variances, Journal Not Posted, Journal Posted). Check Accrued Purchases for the PO afterwards.
9. **Stop before posting.** Variance journals lock the PO, receipt and bill lines until the journal is voided or deleted. Run the Create Journal Entries step in sandbox first, and ask before running it in production.

## Rules
- Receipt: debit Inventory Asset, credit Accrued Purchases. Bill: debit Accrued Purchases, credit Accounts Payable. The difference stays in Accrued Purchases until variances post.
- Variance journal: debit Accrued Purchases, credit the variance accounts from the item record.
- Variances post only for inventory, non-inventory, other charge and service items.
- Method one (Match Bill to Receipt, based on bill lines) suits purchases that span periods. Method two (based on PO lines) needs the PO fully received and billed, or the open lines closed.
- Bill lines and receipt lines with posted variances cannot be edited. Void or delete the variance journal first.
- Vendor bills in Pending Approval show on the Post Vendor Bill Variances page, because NetSuite needs their quantity buckets allocated.
- The Bill Purchase Orders page uses the preferred vendor bill form when POs with different forms are billed together. Bill them one at a time to use a linked form.
- Checking several POs on Bill Purchase Orders puts all items on one bill. OneWorld: same subsidiary and currency only.
- Submit one page at a time on Bill Purchase Orders, or work on other pages is lost.
- The 3 Way Match workflow does not support partially received item receipts.
- Tolerance is a percentage of the evaluated value. Difference is an absolute quantity. Enter a number greater than zero.
- If vendor and subsidiary tolerance fields are blank, the criteria that use them do not run.
- The default quantity and amount exception criteria still run when tolerances are used. They can route a bill that is inside tolerance. Disable them in a copy of the workflow.
- With Bill in Advance of Receipt on and a receipt attached to the bill, the workflow skips exception checks against the receipt. With no receipt attached, the bill is still checked.
- Changes to tolerance limits need the workflow to be run again, Oracle says, after saving.

## Output
1. The match type and the tools it needs, with what is on and off in the account.
2. The documents involved (PO, receipt, bill) with quantity, price, rate and the gap.
3. The journal that should result, in debit and credit lines.
4. The fix, with the order of steps and which ones lock records.
5. Anything left as "verify in your account".

## Example
Request: "Bills within 2 percent should go through, but anything larger over a vendor's PO needs approval. Everything is being routed."

Answer shape: tolerance fields are set on the vendor but the default exception criteria VB Qty Greater Than PO Qty, VB Qty Less Than PO Qty, VB Amt Greater Than PO Amt and VB Amt Less Than PO Amt are still enabled, so any difference routes. Copy the workflow, disable those four, keep the tolerance criteria enabled, release the copy and set the original to Not Running. Fill the Vendor Bill - Purchase Order Amount Tolerance field on the vendor's Financial subtab. Test in sandbox with a bill 1 percent over and one 3 percent over. Check blank subsidiary and item fields do not hide a rule you expect.
