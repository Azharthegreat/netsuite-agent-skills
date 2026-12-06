---
name: sales-order-lifecycle
description: Explains NetSuite sales order statuses (Pending Approval, Pending Fulfillment, Partially Fulfilled, Pending Billing, Billed, Closed, Canceled), what moves an order from one to the next, approvals, item commitment and back orders, fulfillment and billing, closing orders and lines, and diagnoses "why is my sales order stuck in status X". Includes a SuiteQL query to list orders by status. Use when an order will not fulfill or bill, will not approve, shows Pending Billing or Pending Fulfillment unexpectedly, or a user asks how statuses work.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite Sales Order Lifecycle

A sales order has no accounting effect of its own. It is a demand record, and its status is derived from what has happened to its lines: approved, committed, fulfilled, billed, closed. Users read the status as a promise ("it is Pending Billing, so someone must invoice it") and then find the real blocker is a commitment setting, an approval preference or a closed line. This skill maps each status to the events that cause it and gives a diagnosis order.

## When to use
- An order sits in Pending Approval, Pending Fulfillment, Partially Fulfilled or Pending Billing and nobody can say why.
- The order does not appear on the fulfillment or billing queue.
- A user asks what Close Order does, how to close one line, or how to reopen.
- You need a list of orders by status (SuiteQL).

## Workflow
1. **Identify which status table applies.** Oracle documents two lists. The shorter list (no Advanced Shipping) has Closed, Pending Approval, Pending Fulfillment, Partially Fulfilled, Fulfilled, Canceled. The longer list (Advanced Shipping on) adds Pending Billing, Pending Billing/Partially Fulfilled and Billed. Without Advanced Shipping, one invoice or cash sale fulfills and bills the order at the same time, so there is no separate item fulfillment and no Pending Billing. Check Setup > Company > Enable Features > Transactions for Advanced Shipping. Details: `references/status-reference.md`.
2. **Read the record, not the list.** Open the order. Read the Status, then the Items subtab columns Committed, Back Ordered, Fulfilled, Invoiced and Closed. Oracle says the Fulfilled and Invoiced columns show progress per line. Then open Related Records for the item fulfillments and invoices.
3. **Match the status to its blocker.** Work down `references/stuck-diagnosis.md` for the status you see. The usual order of checks: approval, commitment, fulfillment queue filters, invoicing, closed lines.
4. **Decide the fix with the user.** Approving, fulfilling, invoicing, closing and reopening change data. Say what will change and which records it creates, then wait for a yes. Try it in a sandbox first when the fix is a preference change.
5. **Re-read the status after the fix.** The status is set by NetSuite. Oracle states users cannot change it manually, apart from resetting an approved order to Pending Approval (see Rules).
6. **For reporting, use SuiteQL.** `templates/orders-by-status.sql` lists orders by status and counts them. Confirm the columns in the SuiteQL Records Catalog of the account.

## Rules
- The status field is system-maintained. The one documented manual change: an approved order that is Pending Fulfillment can be set back to Pending Approval by selecting that value in Status and saving, provided you have permission to approve and edit sales orders. It is not possible once the order is partially fulfilled.
- Approval is driven by Setup > Accounting > Accounting Preferences > Order Management: **Default Sales Order Status** (Pending Approval or Pending Fulfillment) and **Require Re-approval on Edit of Sales Order**. Editing an order with a role that can approve sales orders does not send it back to Pending Approval.
- Approve at Opportunities > Transactions > Approve Sales Orders (mass approval is available there). The Security Match column shows card AVS and security code checks.
- Commitment: by default, available stock is committed when an item is added to an order. The Commit column on each line has Available Qty, Complete Qty and Do Not Commit. Uncommitted quantity is back ordered. Setting a committed line to Do Not Commit de-commits it.
- The preference **Perform Item Commitment After Transaction Entry** (Order Management) is off by default. When it is on, NetSuite allocates newly available quantities (for example after a receipt) to back orders automatically, in the priority set by Item Commitment Transaction Ordering. When it is off, you choose which orders get new stock through Commit Orders (Transactions > Inventory > Schedule Commit Orders > Run Now, or a schedule). The Commit Orders pages are available only while the preference is off. Your custom role needs Commit Orders at Full.
- **Ship Complete** (customer Financial subtab, or order Shipping subtab) keeps an order out of the fulfillment queue until the whole order is available.
- **Fulfill Based on Commitment** (Order Management, Fulfillment section) has three values: Limit to Committed, Allow Uncommitted, Ignore Commitment. Limit to Committed hides uncommitted lines from fulfillment.
- Drop ship and special order lines are not committed on the sales order.
- **Close Order** button appears only when the order used a standard sales order form, has an amount remaining to bill, and is in Pending Fulfillment, Partially Fulfilled or Pending Billing. Invoice fulfilled items before closing: closing removes the order from the billing and receiving queues.
- Closing one line: edit the order, Items subtab, tick Closed on the line, Done, Save. If the line is partially fulfilled, bill the order first. When every line is fulfilled or closed, the order leaves the billing and receiving queues.
- Reopen an order that has not been billed or fulfilled by clearing Closed on a line or adding a new line. Status returns to Pending Fulfillment or Partially Fulfilled.
- Canceled is terminal. Copy or recreate the order.
- **Invoice in Advance of Fulfillment** (Order Management, Invoicing section) lets you invoice the whole order before it is fully fulfilled, which changes what "Pending Billing" implies.
- SuiteQL status values are single letters on the `transaction` table. Use `BUILTIN.DF(t.status)` for the label rather than hard-coding letters you have not checked.
- Menu paths in Oracle's pages vary by role and release (for example "Transactions > Sales" and "Opportunities > Transactions"). If a path is missing, use global search.

## Output
1. The status the order is in, the two or three facts on the record that explain it, and the blocker.
2. The fix as a numbered list, flagging each step that writes data.
3. For reporting requests, the SuiteQL query and a note on which columns to confirm.
4. A line for anything that depends on a feature or preference you could not see ("verify in your account").

## Example
Request: "Order SO-1042 has been Pending Fulfillment for three weeks. Warehouse says it is not on their list."

Answer shape: open the order, Items subtab. If Committed is 0 and Back Ordered equals the line quantity, the line is not committed (stock, or Do Not Commit, or manual commitment is on and nobody ran Commit Orders). If the customer or order has Ship Complete, a single short line holds the whole order out of the queue. If Committed is correct, check the Fulfill Based on Commitment preference and the location on the lines against the fulfillment filter. Offer the fix (change the line's Commit value, run Commit Orders, or close the unobtainable line) and ask before saving. Use placeholder ids in any shared notes.
