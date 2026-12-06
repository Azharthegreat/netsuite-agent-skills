# Credit memo, cash refund, customer refund

## Which record

| Record | What it is (Oracle) | When |
|---|---|---|
| Credit memo | A credit the customer is due. Does not move money. | Customers billed on invoices. Credit-type RMA. |
| Cash refund | Money returned to a customer who paid at once (cash sale). | Cash-type RMA, or a refund of a cash sale. |
| Customer refund | Records the return of funds to the customer. | After a credit memo, unapplied payment or deposit when the customer wants money back. |

## Issue a credit memo

Transactions > Customers > Issue Credit Memos. Fill customer, date, posting period, items, then Save. From an open invoice, the Credit button opens a credit memo form. A credit memo created that way is applied to that invoice (community report, verify).

## Apply a credit memo (three routes)

1. On the credit memo: Transactions > Customers > Issue Credit Memos > List, Edit. Items subtab, Auto Apply applies to the oldest open invoices or cash sales. Apply subtab, tick specific invoices. Save.
2. On a customer payment: Apply subtab, Credits subtab, tick the credit or Mark All, adjust invoices, check To Apply, Applied and Unapplied, Save. Example from Oracle: a 100 invoice less a 25 credit settled by a single 75 payment.
3. From an open invoice, click Accept Payment, then use route 2.

Requirements: same A/R account on the credit memo and the invoice. Same currency when Multiple Currencies is on.

Auto Apply on a payment does not apply existing credits or deposits. Tick them.

## Refund

- Credit memo to money: Transactions > Customers > Issue Customer Refund. Select customer, bank Account, tick the credits on the Apply subtab (Credits subtab), pick the Refund Method (the customer's original method), Save. Check To Be Printed to print a cheque at Transactions > Management > Print Checks and Forms.
- Card refunds: with a NetSuite merchant account tick Process Credit Card. Without one, process outside NetSuite then tick Credit Card Approved.
- Refund tied to an RMA: Refund Returns lists returns waiting for credit.
- You cannot delete a credit memo that has been refunded.

## GL (Oracle's customer transaction GL page, examples)

| Record | Debit | Credit |
|---|---|---|
| Return authorization | none | none |
| Item receipt for a return | Inventory Asset | Cost of Goods Sold |
| Customer payment | Undeposited Funds | Accounts Receivable |
| Credit memo | Sales Income | Accounts Receivable |

Oracle's page also shows Sales Income as the debit on refund examples. A customer refund that pays out an A/R credit may post differently. Open the GL Impact on your own record (More Actions or the GL Impact button) and have an accountant confirm. This is a process guide, not accounting advice.

## Common issues

| Issue | Cause |
|---|---|
| Return not in Refund Returns | Refund in Advance of Return off and nothing received |
| Credit memo not available on payment | A/R account or currency mismatch, or already applied |
| Cannot delete credit memo | Refunded |
| Stock count did not rise after return | Restock cleared on the receipt (item written off) |
| Credit larger than received quantity | Advanced Receiving off, or credit given in advance |
| Wrong refund method | Refund must match the original payment method |
