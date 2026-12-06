# Commitment and quantity fields

From Oracle's Selling Inventory, Committing Orders, Setting Inventory Allocation Preferences and Order Management Accounting Preferences pages.

## Quantities

| Field | Meaning (Oracle) |
|---|---|
| Quantity On Hand | Units in stock, including committed units |
| Quantity Committed | Units reserved for approved, unfulfilled orders |
| Quantity Available | On hand minus committed |
| Quantity Back Ordered | Units reserved by unfulfilled sales orders that cannot be filled from available stock |

Example from Oracle: 100 on hand, a sales order for 70, so available is 30.

When an item is added to an order the record is checked for availability. If it can be filled, committed rises and available falls. If it cannot, back ordered rises. Drop ship and special order lines are not committed.

## Commit column values

| Value | Behaviour |
|---|---|
| Available Qty | Commits what is available, back orders the rest. Default for new transactions. |
| Complete Qty | Ships only when the whole line quantity can be committed. |
| Do Not Commit | Commits nothing until changed. Setting it after commitment de-commits the quantity. Not allowed for kits and their components. |

On the Commit Orders page, lines set to Do Not Commit are changed to Available Quantity during processing.

## Preferences (Setup > Accounting > Preferences > Accounting Preferences, Order Management subtab)

| Preference | Options and effect |
|---|---|
| Perform Item Commitment After Transaction Entry | Checked: automatic allocation when stock becomes available. Cleared (default): commit manually. |
| Item Commitment Transaction Ordering | Order by Expected Ship Date, Order Priority or Transaction Date. |
| Default Commitment Options | Per transaction type: Available Qty (default), Complete Qty, Do Not Commit. Needs the Sales Orders, Work Orders or Multi-Location Inventory feature. |
| Fulfill Based on Commitment | Limit to Committed, Allow Uncommitted, Ignore Commitment. |
| Allow Overage on Item Fulfillments | More than remaining allowed when on. |
| Default Items to Zero Received/Fulfilled | Lines start at zero when on, otherwise at full quantity. |
| Automatically Set to Firm Committed Quantities in a Wave | Checks Commitment Confirmed on wave lines (Warehouse Management). |
| Create Item Fulfillment at Locations Using Warehouse Management | Per Order or Per Order Line. |

These commit pages and preferences apply only when the Supply Allocation feature is not enabled. If it is, use Oracle's Supply Allocation topics.

## Manual commit pages (Supply Allocation off, automatic commitment off)

- Reallocate Items: you set quantities by hand.
- Commit Orders: NetSuite calculates quantities.
- Commit Order Schedule: Transactions > Inventory > Schedule Commit Orders, with Run Now, a schedule and a Status page.
- Set Order Line to Firm on Commit Orders keeps quantities from being reallocated.

## Automatic de-commitment

Quantity is removed from sales, work and transfer orders when a receipt or adjustment is reduced or deleted, or when the order quantity falls below the committed quantity. With Sales Orders enabled the oldest transaction date is reduced first. With Demand Planning, the oldest date, priority or expected ship date.

## Reasons stock looks available but the line is back ordered

1. Stock is at another location than the line.
2. It is committed to higher priority orders.
3. The line is Do Not Commit or Complete Qty and a shortfall exists.
4. Commitment mode is manual and nobody has run it.
5. The quantity is on hand but not yet received into a bin or status that can be committed (verify inventory status behaviour in your account).
6. The item is firm committed elsewhere (Commitment Confirmed).
