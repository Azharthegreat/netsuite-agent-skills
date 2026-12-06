---
name: item-fulfillment-troubleshooting
description: Diagnoses why a NetSuite sales order cannot be fulfilled, in a fixed order: order status and approval, closed lines, line location, commit setting, committed versus available quantity, back orders, commitment preferences, Ship Complete, kits and drop ship lines, inventory detail (bins, lots, serial numbers), pick pack and ship statuses, and the fulfillment request flow. Use when an order is missing from Fulfill Orders, the Fulfill checkbox is blocked, a quantity cannot be raised, inventory detail is required, or stock looks available but the order shows back ordered.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Item Fulfillment Troubleshooting

"Stock is on the shelf but the order will not ship" has about ten possible causes, and people check them in the order they think of them. The usual wrong guess is available quantity, when the real cause is a line set to Do Not Commit, a line with no location, or an order still in Pending Approval. This skill puts the checks in an order that finds the cause with the fewest steps and changes nothing until the cause is known.

## When to use
- A sales order is missing from the fulfillment queue or Fulfill Orders list.
- The Fulfill box cannot be checked, or the quantity cannot be raised.
- NetSuite asks for inventory detail, or reports a mismatch on a kit.
- Stock shows on hand but the line is back ordered.
- A fulfillment request will not create, or a pick, pack or ship status will not advance.

## Workflow
Work through the checks in this order. Stop at the first failure, report it, and ask before changing anything. Record each result in `templates/fulfillment-diagnosis-worksheet.md`.

1. **Order status.** Open the order. Pending Approval means it is not yet fulfillable. Pending Fulfillment, Partially Fulfilled, and with Advanced Shipping Pending Billing/Partially Fulfilled, are fulfillable. Closed and Canceled are not. Cancel is terminal and cannot be undone. Check Default Sales Order Status and Require Re-approval on Edit of Sales Order in the Order Management accounting preferences if orders keep landing in Pending Approval.
2. **Line status.** On the Items subtab check the Closed column. A closed line is excluded from fulfillment. Oracle describes reopening a line by editing the order and clearing the Closed box, which works only if the line has not been billed or fulfilled.
3. **Line location.** Every line needs a Location (or Inventory Location when Intercompany Cross-Subsidiary Fulfillment is on). Availability and commitment are by location.
4. **Commit setting on the line.** The Commit column has three values. Available Qty: available items ship, the rest are back ordered. Complete Qty: the line ships only when everything is committed. Do Not Commit: nothing is committed until the setting changes. Defaults come from Default Commitment Options for each transaction type. Kits and their components cannot be Do Not Commit.
5. **Ship Complete.** If Ship Complete is checked on the customer (Financial subtab) or on the transaction (Shipping subtab), the order stays out of the queue until every line can ship together. In bulk fulfillment, Respect Ship Complete in Filter By applies this.
6. **Quantities.** Compare Quantity On Hand, Quantity Committed, Quantity Available and Quantity Back Ordered for the item at the line location. Available is on hand minus committed. If the line cannot be filled from available stock, back ordered goes up. The displayed Available is never negative, but replenishment uses the real figure. See `references/commitment-and-quantities.md`.
7. **Commitment mode.** If Perform Item Commitment After Transaction Entry is checked, NetSuite commits as stock appears using Item Commitment Transaction Ordering (expected ship date, order priority or transaction date). If cleared, someone has to commit on the Reallocate Items, Commit Orders or Commit Order Schedule pages. These pages apply when Supply Allocation is not enabled. Check also the Commitment Confirmed (firm) box: firm quantities are not reallocated to other orders.
8. **Fulfill Based on Commitment.** Limit to Committed: cannot fulfill more than committed, cannot add uncommitted items. Allow Uncommitted: more than committed is allowed but on hand may go negative. Ignore Commitment: no commitment checks. If Allow Overage on Item Fulfillments is on, Oracle says this setting should be Ignore Commitment or Allow Uncommitted. Also check Default Items to Zero Received/Fulfilled, which decides whether lines start at zero or full quantity.
9. **Item type.** Drop ship and special order lines are not committed and do not fulfil from stock, see `drop-ship-special-order`. Kits fulfil through their members and show a mismatch error if bin, serial or lot members changed after the order was entered. See `kits-and-matrix-items`. Non-inventory and service lines do not need stock.
10. **Inventory detail.** Bin, lot, serial and inventory status items need inventory detail on the fulfillment. Without the feature the subrecord does not exist. Quantities must be integers and positive for serial and lot items. A bin item with no bin gives a message that the number of bins entered (0) does not equal the item quantity. Check that the chosen bin, lot or status has available quantity at the location. See `lot-and-serial-numbers` and `bins-and-wms-basics`.
11. **Pick, pack and ship.** With Pick, Pack, and Ship on, the Fulfill Orders list shows orders not fully picked. Statuses are Picked, Packed and Shipped. Picked and Packed are non-posting. Shipped posts. The default stage comes from Default Item Fulfillment Stage (Setup > Accounting > Setup Tasks > Shipping). Shipping and Packages subtab data cannot be entered while the record is Picked. You cannot turn Pick, Pack, and Ship off while fulfillments are Picked or Packed. Inventory picked or packed for one order can be reallocated, but you cannot fulfil the other order with it until the first is dealt with.
12. **Fulfillment request flow.** If the account uses fulfillment requests, check that a request exists (Related Records subtab), the lines share one location and shipping group, the location type is valid on the Advanced Order Management setup page, and the request status. See `references/pick-pack-ship-and-requests.md`.

## Rules
- Fulfillments should be entered against the sales order so item and order status are tracked.
- A fulfillment of 0 on every line is not a fulfillment. Check Fulfill and Quantity.
- Do not set Fulfill Based on Commitment to Ignore Commitment to get past an error without telling the user. It allows underwater stock, see `inventory-costing-methods`.
- Do not commit, firm or reallocate in production without the user's agreement: reallocation moves stock between customers' orders.
- De-commitment is automatic when a receipt or adjustment is reduced or deleted, or when the order quantity drops below the committed quantity. It is location specific.
- Select All Orders on Commit Orders is limited to 200 orders at a time.
- A custom role needs Commit Orders at Full to open the Commit Orders page.
- Without Advanced Shipping, fulfillment and invoicing are combined. With it they are separate.
- Partial fulfillment through web services is by `initialize`, not by `createdFrom` alone, from endpoint 2010.1.

## Output
1. The first failed check, named with the record and field.
2. The results of the checks before it, one line each.
3. The fix as steps for a user with the right role, with the effect on other orders.
4. What was not checked and why.

## Example
Request: "SO 5001 for 10 units shows on hand 50 but will not appear in Fulfill Orders."

Answer shape: status is Pending Approval? Closed lines? Then line 1 Commit column: if Do Not Commit, nothing commits, so nothing fulfils under Limit to Committed. If the commit is Available Qty, compare Available at the line Location with the on hand total (stock may be at another location). Check Ship Complete on the customer. State which check failed and what the user needs to change, and warn that committing may take stock from lower priority orders when Perform Item Commitment After Transaction Entry is off.

See also `references/commitment-and-quantities.md`, `sales-order-lifecycle`, `drop-ship-special-order` and `gl-impact-troubleshooting`.
