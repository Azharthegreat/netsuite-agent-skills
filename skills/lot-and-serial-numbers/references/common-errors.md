# Common errors and symptoms

Oracle's pages do not list inventory detail error codes. The message texts below were reported in community discussions and are not Oracle-documented wording. Treat them as search hints, and verify in your account.

| Message or symptom | Likely cause | Check |
|---|---|---|
| "You cannot create an inventory detail for this item" | Item is not numbered or bin tracked, or the feature is off, or the subrecord is created on the wrong line | Item type, Lot Tracking and Serialized Inventory, line index |
| "Please configure the inventory detail" | Required detail missing at save, often for bin items or numbered items on a script-created transaction | Quantities and numbers on the assignment sublist |
| "This serial number already exists in inventory. Please enter a different serial number." | `receiptinventorynumber` repeats a serial number the item already has | Search the number before creating it |
| "Invalid issueinventorynumber reference key" | `issueinventorynumber` was given the lot or serial text, or an id that belongs to another item. The field takes the internal id of the Inventory Number record | Look up the id with an `inventorynumber` search filtered by item and number |
| Script worked, then broke after the account moved to advanced bins | Scripts written for basic Bin Management stop working with Advanced Bin / Numbered Inventory Management | Rewrite with the subrecord pattern |
| Subrecord access throws an error | Advanced Bin / Numbered Inventory Management is off | Enable Features, Items & Inventory subtab |
| SOAP code fails on inventory fields | Endpoint older than 2011.2 | Use 2011.2 or later |
| Lot lists show available stock but the location shows zero | Numbers not assigned at commitment, mismatch until fulfillment completes | Assign numbers at commit, check Commitment Confirmed, see below |
| Cannot change lot or serial on a transfer order receipt | Field is locked on receipts | Change it on the fulfillment before receipt |
| Serial or lot item missing from the adjustment worksheet | Worksheet excludes them | Use Adjust Inventory |
| Lot not offered on a sale | Status excludes it from commitment, or the lot is not at that location | Inventory Status settings, location on the line |
| Cannot turn an inventory item into a serialized item | Not supported | Create a new item |

## Lot level versus location level availability

Oracle's scenarios: two sales orders commit 10 each from a location with 20, with no lot numbers on the orders. Before the fulfillments assign lots, the lot Available figures add up to 20 while Quantity Available for the location is 0. After a full fulfillment both read 0. After partial fulfillments the gap persists, and repeated partial fulfillments make it harder to trace.

Prevent it:
- Assign lot or serial quantities and fully commit each line when you create the order.
- Check Commitment Confirmed on the sales order line. With Supply Allocation disabled this blocks further commitment to that line.
- Supply Allocation disabled: for real-time commitment turn on Perform Item Commitment After Transaction Entry (Accounting Preferences, Order Management), or commit manually on the Reallocate Items page.
- Supply Allocation enabled: turn on Perform Supply Allocation After Transaction Entry, Update or Delete in Demand Preferences, or commit manually on Reallocate Items.
- For scheduled commitment, check Set Order Line Firm on the Commit Orders or Order Allocation schedule.

## Debug routine for a script

1. Log the item type, the item's numbered setting and the line quantity before touching the subrecord.
2. Log each assignment value and quantity you set.
3. Catch `e.name` and `e.message` around `save()` and log both with the record type and the line.
4. Run in sandbox with a fresh unique number. If it passes, the earlier failure was uniqueness or setup.
5. Read the saved record back and compare the assignment lines.
