# Why is my order stuck in status X

Check in this order. Stop at the first hit. Every check is read-only. Anything that saves a record needs the user's yes.

## Pending Approval

1. Setup > Accounting > Accounting Preferences > Order Management: Default Sales Order Status. If it is Pending Approval, every new order starts here by design. A status can still be chosen per order at entry.
2. Who approves? Opportunities > Transactions > Approve Sales Orders lists them. The user needs permission to approve sales orders (Oracle does not name a role). Orders can be filtered by Supervisor and date there.
3. Require Re-approval on Edit of Sales Order: if on, an edit by a role without approve permission sends an approved order back. A role that can approve does not trigger it.
4. Web store orders appear in the same list.
5. Advanced approval routing or a SuiteFlow workflow can also hold orders. Check Customization > Workflow > Workflows for one on the Sales Order record. Not covered by the pages used. Verify in your account.

## Pending Fulfillment, but the warehouse sees nothing

1. Items subtab: Committed, Back Ordered, Commit column. Committed 0 with Back Ordered equal to the quantity means no stock was allocated.
2. Commit column value. Do Not Commit holds stock back. Complete Qty ships the line only when all of it is committed.
3. Perform Item Commitment After Transaction Entry. When off, stock that arrives after the order was entered is not allocated to back orders until someone runs Commit Orders (Transactions > Inventory > Schedule Commit Orders, Run Now, or a schedule). Status of the run: the same menu, Status. When on, allocation of new stock is automatic and follows Item Commitment Transaction Ordering.
4. Fulfill Based on Commitment = Limit to Committed hides uncommitted lines.
5. Ship Complete on the customer (Financial subtab) or the order (Shipping subtab). One short line holds the whole order. In bulk fulfillment, the filter value Respect Ship Complete exists.
6. Location. With Multi-Location Inventory, commitment and de-commitment apply per location. A line with the wrong location commits nothing. The bulk fulfillment page can be limited by the order's location (Filter Bulk Fulfillment Page by Location).
7. Drop ship and special order lines are not committed. They are fulfilled through their purchase orders.
8. Kits: components cannot be set to Do Not Commit, and Do Not Commit lines are changed to Available Quantity when Commit Orders processes them.
9. A line marked Closed will not fulfill. Open the Closed column.

## Partially Fulfilled and never finishes

1. Remaining lines back ordered: receive stock, or reallocate.
2. Remaining lines no longer wanted: close the lines (edit order, Closed, Done, Save). Bill what was fulfilled first.
3. A partially fulfilled order cannot be reset to Pending Approval.
4. Allow Overage on Item Fulfillments (Order Management, Fulfillment) controls whether fulfilling above the remaining quantity is accepted. Verify in your account before relying on it.

## Pending Billing, or fulfilled but not invoiced

1. Items subtab: Fulfilled greater than Invoiced means billable quantity exists. Create the invoice or cash sale from the order or from the billing queue.
2. Was the order closed with unbilled fulfilled quantity? Close Order removes it from the billing queue. Reopen is possible only when nothing was billed or fulfilled, so otherwise create the invoice from the related fulfillment if your account allows, or ask an accountant. Verify in your account.
3. Invoice in Advance of Fulfillment on: the order can be invoiced in full before shipping, so Billed may show before Fulfilled.
4. Billing schedules on the order create invoices on their own dates. Check Base Invoice Date on Billing Schedule Date.
5. Community reports describe approved orders landing in Pending Billing instead of Pending Fulfillment. Oracle gives no explanation in the pages read. Treat as unverified.

## Closed when it should not be

1. Check each line's Closed column. Closing all lines closes the order.
2. A script or mass update may close lines. Check System Notes on the order.
3. Reopen: edit the order, scroll to the Closed column, click Yes so a box appears, clear it, Save. Works only if nothing was billed or fulfilled.

## Close Order button missing

All three must hold: standard sales order form, an amount remaining to bill, status Pending Fulfillment, Partially Fulfilled or Pending Billing. Custom forms may hide the button.

## Gather before escalating

- Status and form used.
- Items subtab columns for the affected lines.
- Related Records list.
- Values of the four Order Management preferences named above.
- Whether Advanced Shipping is on.
