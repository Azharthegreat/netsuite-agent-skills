---
name: customer-deposits
description: Explains NetSuite customer deposits: recording a deposit directly or from a sales order (Create Deposit), deposit statuses, applying a deposit to an invoice with a Deposit Application, unapplied deposits, refunding a deposit with a customer refund, the liability and GL effect, balance reporting, and common pitfalls. Use when a customer prepaid an order, a deposit will not apply, the sales order does not show the deposit, a deposit must be refunded, or the Customer Deposits liability does not tie out.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite Customer Deposits

A customer deposit is money received before the invoice exists. NetSuite books it as a liability, not as A/R and not as income, until a Deposit Application ties it to an invoice. The usual confusion: the sales order still shows its full balance, the deposit is "stuck" because it was linked to one order, or someone refunds it by deleting records instead of using a customer refund. This skill sets the flow and the checks.

## When to use
- A customer prepaid a sales order and you must record, apply or refund the money.
- The deposit does not appear on the payment's Deposits subtab, or will not apply.
- The sales order balance ignores the deposit.
- The Customer Deposits liability or a customer's Customer Deposit Balance looks wrong.
- Someone asks how a deposit differs from the bank Deposit record or from an unapplied payment.

## Workflow
1. **Confirm the feature and permissions.** Customer deposits need the A/R feature (Setup > Company > Enable Features > Accounting subtab). The role needs the Customer Deposit permission. The Customer Deposits GL account is created with the first deposit record.
2. **Decide how to record it.**
   - Direct: Customers > Accounts Receivable > Record Customer Deposits. Pick Customer (cannot be changed after saving), Payment Amount, and Account: a bank account, or Undep. Funds.
   - From the order: after saving a new sales order, click Create Deposit. The button shows on forms without terms or a payment method, such as the Sales Order-Invoice form, and only for orders not yet billed.
3. **Know what an order-linked deposit does.** It is linked to the originating sales order (read-only Sales Order field on the deposit), cannot be applied to other invoices, and is applied automatically when that order is invoiced. Several deposits can sit on one order. Any amount above the order total is not linked and can be applied to any invoice.
4. **Apply when the invoice exists.** Two routes. From the deposit: Customers > Accounts Receivable > Record Customer Deposits > List, View, Apply, tick invoices, Save (creates a Deposit Application). Or from the customer payment: Apply subtab, Deposits subtab, tick or Mark All, then the Invoices subtab. Auto Apply does not apply deposits.
5. **Track what is left.** Deposit record > Applied To subtab shows dates and amounts applied. The customer record's Financial subtab shows Customer Deposit Balance (total of unapplied deposits). See `references/gl-and-balances.md` for balance by order.
6. **Refund.** Transactions > Customers > Issue Customer Refund. Select the customer, then Apply > Deposits, tick the open unapplied deposits to refund, Save. Saving creates a Deposit Application that applies the deposit to the refund. Pick the refund method that matches the original payment.
7. **Stop before writes.** Recording, applying, refunding, editing or deleting move liability, A/R and cash. State the records that will be created and wait for a yes. Sandbox first when testing a new flow.
8. **Verify.** Deposit status and Applied To, invoice Amount Due, customer Deposit Balance, and the Customer Deposits account register.

## Rules
- A deposit is a liability. In the GL it sits as an Other Current Liability and does not change the customer's A/R balance. Oracle's GL page example: a customer deposit debits Undeposited Funds and credits Customer Deposits.
- Deposit statuses (Oracle): Unapproved payment (the deposit failed, for example insufficient funds or a lost or stolen card), Not deposited (processing, funds not yet deposited), Deposited (funds deposited). Oracle's recording page lists only these three. Deposit lists in live accounts also show Fully Applied once nothing is left to apply (Oracle Community reports, verify in your account), so read the Applied To subtab rather than the status to judge the balance.
- Account choice: a bank account posts to that account at once. Undep. Funds posts to Undeposited Funds, where the item then appears on Make Deposits.
- The unapplied part of a deposit created from a sales order can be used as a credit only when the order is Billed, Canceled or Closed.
- Auto Apply on a customer payment applies the payment amount to the oldest invoices. It does not apply existing credits or deposits.
- With Consolidated Payments, deposits from a customer or its subcustomers can be applied to any open invoice in the hierarchy.
- With Multiple Currencies, the Apply lists are filtered by currency. A deposit applies only to invoices in its currency.
- Editing a customer refund that includes a deposit application does not let you change the application. Delete the refund and create a new one.
- Do not map both a payment method and a customer deposit to the same order in an integration, or NetSuite rejects the deposit (an integration vendor's note, not Oracle core help). Use one route per order.
- Do not delete a deposit to "fix" a mistake without checking Applied To and any refund. Use the refund route for returning money.
- The sales order does not show deposits received (community reports). Oracle's own approach is two custom body fields and a saved search. See `references/gl-and-balances.md`.
- SuiteQL types: `CustDep` (customer deposit), `DepAppl` (deposit application), `CustRfnd` (customer refund). Confirm the codes and amount columns in the Records Catalog first. `templates/deposit-balance.sql` is a starting point.
- This is a process guide, not accounting advice. Confirm revenue and liability treatment with the accounting owner.

## Output
1. The deposit, order and invoice facts: amounts, status, linked order, what is applied.
2. The reason it is stuck or mismatched.
3. The fix as numbered steps with write steps flagged.
4. A before and after check list (deposit balance, invoice due, liability account).
5. A line for anything you could not see ("verify in your account").

## Example
Request: "Customer paid 2,000 up front on SO-5001 (total 5,000). We invoiced 5,000 and the customer still owes 5,000."

Answer shape: check how the deposit was recorded. If it was created with Create Deposit on the order, it is reserved and should have applied when the order was invoiced. If it was recorded through Record Customer Deposits and not linked, nothing applies it. Open the deposit, Applied To subtab: empty means unapplied. Apply it from the deposit (Apply button, tick the invoice) or from the customer payment's Deposits subtab. Check the invoice Amount Due drops to 3,000 and the customer Deposit Balance drops by 2,000. Ask before saving the application.
