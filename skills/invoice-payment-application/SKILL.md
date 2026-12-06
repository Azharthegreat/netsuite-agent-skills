---
name: invoice-payment-application
description: Explains how NetSuite customer payments are applied to invoices, including partial payments, unapplied amounts and overpayments, credit memos and customer deposits applied on the payment, payment discounts (Discount Taken), Undeposited Funds versus a bank account, Make Deposits and the Deposit record, and the common causes of "the invoice is still open" or "the deposit total does not match the bank". Use when a payment does not clear an invoice, an unapplied balance appears, a credit or deposit will not apply, or Undeposited Funds will not reconcile.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite Invoice Payment Application

Cash application goes wrong in small, repeatable ways. The payment was saved with nothing ticked on the Apply subtab. A credit memo sits unused because Auto Apply does not touch credits. A payment posted straight to the bank account was then also put on a deposit. An A/R account or currency mismatch hides the invoice from the list. This skill gives the order to check and the rules behind each symptom.

## When to use
- An invoice stays Open after a payment, or shows Paid In Full unexpectedly.
- A payment shows an unapplied amount, or a customer has an overpayment.
- A credit memo or customer deposit does not appear or will not apply.
- A prompt payment discount was missed or taken wrongly.
- The Make Deposits list, the Undeposited Funds balance or a deposit total does not match the bank.

## Workflow
1. **Name the records.** Get the customer, the invoice number(s), the payment number and the deposit number if any. Open the payment first, not the invoice.
2. **Read the payment.** On the Customer Payment, check Customer, A/R Account, Currency, Date and posting period, Payment Amount, and whether Account (a bank account) or Undep. Funds was chosen. Then read the Apply subtab: which invoices are ticked, the Discount Taken per row, and the To Apply, Applied and Unapplied header amounts.
3. **Match the invoice to the payment.** The invoice must be charged to the same A/R account, and in the payment's currency when Multiple Currencies is on, or it will not be listed. Check the customer is the same, or a parent when Consolidated Payments is on.
4. **Check credits and deposits.** On the Apply subtab open the Credits and Deposits subtabs. Auto Apply applies the Payment Amount to the oldest invoices but does not apply existing credits or deposits. They have to be ticked, or Mark All used.
5. **Check the discount.** If terms carry a prompt payment discount, the invoice Billing subtab shows an Amount After Discount. The payment takes a discount only through the Discount Taken column. Changing the payment date can change what is available. Verify in your account.
6. **Check the deposit side.** For cash and cheques posted to Undep. Funds, the payment must appear on the Payments subtab of Make Deposits until it is deposited. For payments posted to a bank account, no deposit is needed.
7. **Propose the correction.** Editing an applied payment, deleting a payment or deposit, or reapplying changes the ledger and may reopen reconciled periods. State what changes and wait for a yes. Sandbox first when testing a method.
8. **Verify.** Re-open the invoice: Amount Due, Status, Related Records. Check the customer's balance and the Undeposited Funds register.

## Rules
- Record a payment at Customers > Accounts Receivable > Accept Customer Payments (Oracle also shows Transactions > Customers > Accept Customer Payments). Minimum: Customer, Payment Amount and the A/R Account if more than one exists.
- Ways to apply on the Apply subtab: enter Payment Amount and tick Auto Apply, or leave the amount empty and tick invoices, or enter the amount and tick specific invoices, or enter the amount and clear every box to leave it unapplied. NetSuite remembers your last Auto Apply setting.
- Oracle states that a payment larger than the amount owed creates a customer deposit for the remainder. Test what your account does, because the unapplied amount may instead be left on the payment. See `references/mismatch-causes.md`. Verify in your account.
- If applied credit and a discount bring the Payment Amount to zero, a Customer Payment is still created to track the discount's GL impact.
- Credit memos on a payment: Apply subtab, Credits subtab. Deposits: Apply subtab, Deposits subtab. Both have Mark All.
- The unapplied part of a deposit created from a sales order can be used as a credit only when the sales order is Billed, Canceled or Closed.
- A credit memo applies only to invoices with the same A/R account, and in the same currency with Multiple Currencies.
- **Account** is for a payment already in the bank. **Undep. Funds** is for cash or cheques you will deposit later. Credit card payments credited by the bank automatically use Account.
- Make Deposits (Transactions > Bank > Make Deposits): the Payments subtab lists payments posted to Undeposited Funds. Other Deposits is for money that was not a payment to Undeposited Funds. Cash Back is a third subtab. A custom role needs the Deposit permission.
- Do not deposit a payment you already posted to a bank account. That counts the money twice.
- You cannot change a zero payment amount on the Payments subtab. If the deposit Amount column is blank (different currency), enter it manually.
- Changing a deposit amount prompts you to unreconcile the bank statement period. Changing only the account does not.
- If another user deletes a payment while you are building a deposit, you cannot save the deposit.
- The word "deposit" names two things. A **Customer Deposit** is an advance payment (a liability). A **Deposit** is the bank record created by Make Deposits. Ask which one the user means. See `customer-deposits` for the first.
- SuiteQL can list open invoices and payments, but the columns for unapplied and unpaid amounts must be confirmed in your account first. `templates/open-items.sql` is a starting point.

## Output
1. What the payment, invoice and deposit records show now (amounts, accounts, currency, status).
2. The cause, picked from `references/mismatch-causes.md`, with the field that proves it.
3. The correction as numbered steps, flagging the ones that edit or delete records.
4. A check list to run afterwards.
5. A line for anything that depends on account setup ("verify in your account").

## Example
Request: "Customer paid 1,000 by cheque against INV-2001 (800) and INV-2002 (200). INV-2002 is still open."

Answer shape: open the payment. If Unapplied is 200 the payment was saved with only INV-2001 ticked. Edit the payment, open the Apply subtab, tick INV-2002, confirm To Apply equals Applied and Unapplied is 0, then save (ask first). If INV-2002 is not in the list, compare its A/R account and currency with the payment's. If a credit memo exists for the customer, check the Credits subtab, because Auto Apply ignores credits. Last, since the cheque went to Undep. Funds, confirm it is on the next Make Deposits Payments subtab.
