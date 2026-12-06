# Inventory transfer, bin transfer and transfer order

Sources: Oracle's Basic Inventory Transfers, Inventory Transfer Orders, Entering, Fulfilling and Receiving Transfer Orders, Bin Transfers.

## Which one

| Need | Use | Path |
|---|---|---|
| Move between bins in one location | Bin Transfer | Transactions > Inventory > Bin Transfer |
| Move between locations, one step | Inventory Transfer | Transactions > Inventory > Transfer Inventory |
| Move between locations, stages and in-transit tracking | Transfer Order | Transactions > Inventory > Enter Transfer Orders |
| Between subsidiaries (OneWorld) | Intercompany Transfer Order | Transactions > Inventory > Enter Intercompany Transfer Orders |

Transfer orders need Multi-Location Inventory.

## Basic Inventory Transfer

Fields: Date, Posting Period, Ref. No., Memo, From Location, To Location, Department, Class. Lines: Item, Qty On Hand (read only), Qty to Transfer, Serial/Lot numbers, From Bins (default the preferred From bin), To Bins. On save the From location goes down and the To location goes up. Serial numbers need one per unit. Lot numbers use `LOT#(Quantity)` and must total the transfer quantity. The cost posting for a basic transfer is not described on the page used. Verify in your account.

## Transfer order lifecycle

| Step | Status | What changes |
|---|---|---|
| Enter | Pending Approval or Pending Fulfillment, per preference | Nothing moves yet |
| Approve (Transactions > Inventory > Approve Transfer Orders) | Pending Fulfillment | Stock committed at the source. On Order rises at the destination |
| Fulfill (Transactions > Sales > Fulfill Orders with Transaction Type Transfer Order, or the Fulfill button on the order) | Pending Receipt | Source On Hand falls. Value moves from the inventory asset account to Inventory in Transit |
| Receive (Receive button, or Transactions > Purchases > Receive Order for bulk) | Received | Destination quantity and value rise. Value leaves Inventory in Transit. Destination On Order falls |
| Reject | Rejected | Not approved and cancelled |

While items are in transit you cannot change Item, Quantity or Location on the order.

## Commit options per line (Commit column)

- Available Qty: commit what is available, back-order the rest.
- Complete Qty: ship the line only when all of it is committed.
- Do Not Commit: nothing committed until you change it.

## Fulfill Based on Commitment preference

- Ignore Commitment: the quantity field is disabled on the fulfillment.
- Allow Uncommitted: partly committed lines appear with their committed quantity. Set the quantity equal to the line quantity to fulfill them.
- Limit to Committed: the Fulfill button does not appear if no line is fully committed.

## Cost fields

- Transfer Price: defaults from the item record, or zero. Declared value for shipping and insurance.
- Use Item Cost as Transfer Cost: defaults from the accounting preference. If enabled the transfer price is not used for cost accounting. If disabled the transfer price is used and items without one are valued at zero on receipt. Oracle ties this to Standard costing items. With approval routing it can change only until approval.
- Partial fulfillment of a line is allowed only when Use Item Cost as Transfer Cost is enabled for the order, and the receipt must match the partial quantity.
- With Multiple Currencies the receipt uses the exchange rate between the source and destination locations.

## Receiving rules

- Cannot receive more than the transfer order quantity. Receipt quantity must match the fulfillment quantity.
- Lot and serial numbers cannot be changed on the receipt. Change them on the fulfillment first.
- Receipt date cannot be earlier than the shipment date.
- Receipt defaults to the destination department and class, unless unavailable at the destination subsidiary.
- Fixing numbers on received orders: use an inventory adjustment, or delete the item receipts before updating the originating transactions.

## Location restrictions

A user limited to one location can create an order, but it needs approval, and the source location must be entered to approve it. Edit and copy need access to both locations. Fulfill needs the source. Receive needs the destination.

## Multi-book (OneWorld)

If a secondary book exists in the source subsidiary but not the destination, the destination posts no cost at transfer time. If it exists in the destination only, the primary book's transfer cost is used for the secondary book.
