---
name: returns-rma-credit-memo
description: Walks the NetSuite customer return flow: return authorization (RMA) entry and approval, item receipt and restock, credit memo versus cash refund, applying credit memos, customer refunds, closing return lines, return authorization statuses with and without Advanced Receiving, and the preferences that change the flow. Use when an RMA is stuck in Pending Approval, Pending Receipt or Pending Refund, a credit memo or refund will not appear, returned stock did not restock, or a user asks how to credit a customer for a return.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite Returns, RMA and Credit Memos

A return crosses four records: the return authorization, the item receipt, the credit memo or cash refund, and sometimes a customer refund. People look at the RMA status and guess. The status is only a summary of what the other records did. This skill names each step, the menu entry, the status it produces, and the settings that make a step disappear or wait.

## When to use
- An RMA is stuck in Pending Approval, Pending Receipt or Pending Refund.
- The return is not listed on Refund Returns, or the Receive button is missing.
- Returned items did not return to inventory, or were written off.
- The user must pick between a credit memo and a refund, or apply or refund a credit memo.
- A credit memo cannot be deleted or edited.

## Workflow
1. **Find the RMA and its type.** Open the return authorization. Note the form (credit type creates a credit memo, cash type creates a cash refund, per Oracle), Status, and the lines. Open Related Records, Receipts & Refunds tab to see item receipts, credit memos and cash refunds already created.
2. **Match status to step.** Use `references/statuses.md`. Which table applies depends on whether Advanced Receiving is on.
3. **Approval.** Setup > Accounting > Accounting Preferences > Order Management, Default Return Auth. Status. If it is Pending Approval, an approver must approve before anything else happens.
4. **Receiving.** Open an RMA in Pending Receipt and click Receive, or use Transactions > Customers > Receive Returned Order. Tick Receive per line, enter Quantity, and decide Restock. Credit is given only for what is received.
5. **Crediting.** Use Transactions > Customers > Refund Returns, pick the customer, tick the return in the Credit/Refund column, Submit, review and Save. A credit memo or cash refund opens depending on the RMA type.
6. **Applying or refunding a credit memo.** Apply on the credit memo, on a customer payment, or refund the amount with a customer refund. See `references/credit-memo-and-refund.md`.
7. **Close lines you no longer expect.** Closing lines on the RMA ends the wait for them.
8. **Confirm the writes first.** Receiving changes inventory and asset value. Crediting and refunding change A/R and cash. Say which records will be created, and wait for a yes. Try preference changes in a sandbox.
9. **Verify.** Re-open the RMA: status, Related Records, then the item's quantity on hand and the customer's balance.

## Rules
- Oracle's process order: issue RMA, approve, receive, issue credit memo, refund, close line items.
- **Refund in Advance of Return** (Order Management preference): on, you can credit or refund before items arrive. Off, you wait for the receipt. With it off, orders with only receivable items do not appear in the Refund Returns list until received.
- With Advanced Receiving, you must receive items before crediting. For partial receipts, you credit only the quantity received.
- **Restock** on the item receipt: ticked, the item goes back into inventory and inventory count and value increase. Cleared, it is written off, not added to inventory, and logged as an expense with the lost income posted as a loss. The preference Restock Returned Items sets the default. The write-off account comes from the preference Write-Off Account for Returns.
- A return authorization has no accounting effect until items are received (Oracle GL page: no posting, expected returns only). The receipt moves value into the Inventory Asset account.
- A credit memo created from a return authorization has no inventory impact. A stand-alone credit memo does.
- A credit memo does not move money. Refunding is a separate step. You cannot delete a credit memo that has been refunded.
- A cash refund belongs to cash sales (money paid at once). Customers billed on invoices get a credit memo, then a customer refund if they want money back.
- A refund must use the customer's original payment method (Oracle, refund method subtab).
- Closed accounting periods cannot be posted into. Receipt, credit memo and refund dates must fall in an open period.
- Preference name drift: the Order Management page calls the non-approval default for returns Pending Fulfillment, others call it Pending Receipt. Read the actual option in the account.
- Minimum Return Quantity: if Enforce Minimum Quantity on Return Authorizations is on (Items/Transactions tab, Other Item Preferences), a return below the item's minimum order quantity is rejected.
- Menu paths in Oracle's pages differ by version and role. Use global search if one is missing.

## Output
1. The RMA type, status and the records already linked to it.
2. The step it is waiting for and why (preference, missing receipt, approval).
3. The next action as numbered steps, flagging the ones that write.
4. Whether to use a credit memo, a refund, or both, with the reason.
5. A line for anything you could not see ("verify in your account").

## Example
Request: "Customer returned 3 of 5 units. RMA says Pending Receipt. Warehouse already counted them."

Answer shape: with Advanced Receiving on, Pending Receipt means no item receipt exists. Open the RMA and click Receive (or Receive Returned Order), tick the line, enter 3, set Restock according to the stock condition, and save. The status should move to Partially Received. The remaining 2 stay open: either wait, or close that line. Then Refund Returns for the 3 received units, which opens a credit memo for a credit-type RMA. Applying that credit to an open invoice or refunding it is the last step. Ask before saving the receipt, because it changes inventory value.
