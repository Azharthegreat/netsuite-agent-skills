---
name: lot-and-serial-numbers
description: Covers lot numbered and serialized inventory in NetSuite: enabling Lot Tracking and Serialized Inventory, the Inventory Detail subrecord on item receipts, fulfillments, adjustments and transfers, expiration dates, receiptinventorynumber versus issueinventorynumber, and scripting the inventoryassignment sublist in SuiteScript 2.1. Use when a receipt or fulfillment asks for inventory detail, a script fails to assign lot or serial numbers, available quantity differs by lot and by location, or a lot is close to expiry.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite Lot and Serial Numbers

Numbered items add a second layer of stock: besides quantity at a location, NetSuite tracks quantity per lot or per serial. That layer lives in the Inventory Detail subrecord on every transaction line that moves the item. Most failures come from three places: the feature is off or half on, the script sets the wrong number field for the direction of the transaction, or numbers are not assigned when stock is committed. This skill covers the setup, the entry on each transaction, and the scripting rules. It is a process guide, not accounting advice.

## When to use
- Setting up Lot Tracking or Serialized Inventory, or moving to Advanced Bin / Numbered Inventory Management.
- A receipt, fulfillment, adjustment or transfer needs lot or serial numbers and the user does not know where to enter them.
- A User Event, Map/Reduce or import script must create or read inventory assignments.
- Lot level available quantity disagrees with the location quantity.
- Expiry dates and expiry warnings.

## Workflow
1. **Check the features.** Setup > Company > Enable Features, Items & Inventory subtab: Inventory, then Lot Tracking and/or Serialized Inventory. Existing inventory items cannot be converted to serialized, create new items. For bins on numbered items, Advanced Bin / Numbered Inventory Management is needed. See `references/setup-and-entry.md`.
2. **Find out which mode the account is in.** Without Advanced Bin / Numbered Inventory Management, numbers are typed in the Serial/Lot Numbers column. With it, the Inventory Detail icon opens a popup, and the data is an Inventory Detail subrecord with an inventory assignment sublist.
3. **Enter numbers by direction.** Inbound (receipts, positive adjustments, assembly builds): you create numbers. Outbound (fulfillments, invoices, negative adjustments, status changes): you choose existing numbers. Details per transaction are in `references/setup-and-entry.md`.
4. **Script it.** Get the subrecord from the parent line, add lines to `inventoryassignment`, and set `receiptinventorynumber` (number text) for inbound or `issueinventorynumber` (internal id of the existing Inventory Number record) for outbound, never both. Use `references/scripting-inventory-detail.md` and `templates/inventory-detail-helper.js`.
5. **Check expiry.** Set Days Before Lot Expiration Warning (Setup > Accounting > Preferences > Accounting Preferences, Items/Transactions subtab) so NetSuite warns when a near-expiry lot is sold.
6. **Reconcile.** On the item record compare the lot or serial list with location quantity. Where they differ read `references/common-errors.md`.
7. **Report.** Give the setup state, the number fields used by direction, and anything unverified. Ask before running a script that creates inventory numbers in production, because receipt numbers must be unique and cannot be casually undone. Sandbox first.

## Rules
- The Inventory Detail subrecord exists only with Advanced Bin / Numbered Inventory Management. Without it, accessing the data produces an error.
- Server scripts reach the subrecord through the parent record. Add, get, update and delete happen inside an operation on the parent, never on its own.
- `receiptinventorynumber` (Receipt Inventory Number): lot or serial numbers that add stock. Item receipts, positive adjustments, purchase orders. Oracle's example says to use a unique value without giving a scope. Inventory numbers belong to an item: a serial number must not already exist for that item, while receiving a lot number the item already has adds quantity to that lot instead of failing (verify in your account).
- `issueinventorynumber` (Issue Inventory Number): existing numbers being removed. Sales orders, item fulfillments, inventory status changes, negative adjustments. Oracle says do not set both in the same script.
- `issueinventorynumber` is a select (list/record) field, not text. Its value is the internal id of the Inventory Number record (record type `inventorynumber`), so look the id up first by item and number text, then set that id with `setSublistValue` or `setCurrentSublistValue`. Passing the number text as the value fails (community reports show an "Invalid issueinventorynumber reference key" error). `receiptinventorynumber` is the free-text one.
- Standard mode: `getSublistSubrecord({ sublistId: 'item', fieldId: 'inventorydetail', line })`, then `insertLine` and `setSublistValue` on `inventoryassignment`. No commits needed, and the subrecord is saved with the parent.
- Dynamic mode: `selectLine` or `selectNewLine` on the item sublist, `getCurrentSublistSubrecord`, `selectNewLine` on `inventoryassignment`, set values, `commitLine` on the assignment, then `commitLine` on the item line, then save.
- Body-field subrecords (Assembly Build, for example) use `getSubrecord({ fieldId: 'inventorydetail' })`.
- Assignment quantities must add up to the line quantity. Verify the exact error for a mismatch in your account.
- Serial numbers: one per unit. A line of quantity 2 needs two serial numbers.
- Lot numbers in the UI text field: `LOT#(Quantity)`, for example `ABC1234(100)`.
- Worksheets do not take lot or serial items. Use Adjust Inventory.
- Transfer orders: if you enter serial numbers on the order, enter them for every item. The Serial/Lot Numbers field is then locked on the fulfillment. It is always locked on the receipt. Fix numbers on the fulfillment before receiving.
- Assign numbers at the same time as commitment. Otherwise lot level Available and location Quantity Available drift apart until the fulfillment completes.
- Turning on Advanced Bin / Numbered Inventory Management breaks scripts and SOAP code written for basic Bin Management, and lot or serial items that use bins are not placed in a bin. Plan a putaway worksheet pass after enabling.
- SOAP: the Inventory Detail subrecord needs the 2011.2 endpoint or later.
- Lot Auto Numbering is a SuiteApp. Mark that clearly when you describe auto-generated numbers beyond the built-in Autogenerate Numbers button in the Inventory Detail popup.

## Output
1. Setup state: features on, mode (basic or advanced), item types.
2. Where numbers are entered on each transaction the user asked about.
3. For scripts: the field by direction, the mode (standard or dynamic), and the template call.
4. A sandbox test with one receipt, one fulfillment and one adjustment.
5. A line for anything marked "verify in your account".

## Example
Request: "Our User Event creates item receipts from a PO but the lot is never saved."

Answer shape: confirm Advanced Bin / Numbered Inventory Management is on and the item is lot numbered. On the receipt line fetch the Inventory Detail subrecord from the parent line, add one `inventoryassignment` line with `receiptinventorynumber` and `quantity` equal to the line quantity, and commit lines if the receipt is in dynamic mode. Check the lot value is unique and that you did not also set `issueinventorynumber`. Send a test through sandbox and read the saved receipt back.
