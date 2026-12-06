# Inventory detail on item lines

From Oracle's help pages on subrecords on sublist lines. Field ids are those used in Oracle's examples.

## Shape

- The item sublist line has a summary field `inventorydetail`. In the Records Browser a subrecord field is of type summary.
- The subrecord has its own sublist `inventoryassignment`. Each line holds `quantity` and a lot or serial number field.
- The subrecord is linked to only one field on the line.
- You do not save the subrecord on its own. Save the parent record.

## Fields on `inventoryassignment`

| Field id | Use |
|---|---|
| `quantity` | Quantity assigned to the number |
| `receiptinventorynumber` | Number to add to inventory (purchase orders and other transactions that add inventory) |
| `issueinventorynumber` | Existing number to pick (sales orders, item fulfillments, transactions that remove inventory). A select field: the value is the internal id of the inventory number record, not the lot text (verify in your account) |

Oracle: do not set both fields in the same script.

## Standard mode

1. `rec.insertLine({ sublistId: 'item', line: 0 })` and set `item` and `quantity` with `setSublistValue`.
2. `const subrec = rec.getSublistSubrecord({ sublistId: 'item', fieldId: 'inventorydetail', line: 0 })`.
3. `subrec.insertLine({ sublistId: 'inventoryassignment', line: 0 })`, then `subrec.setSublistValue` for `quantity` and the number field.
4. `rec.save()`. No explicit save of the subrecord.

To edit an existing detail: load the record, `getSublistSubrecord` for the line, `setSublistValue` on `inventoryassignment` (Oracle's edit example sets `receiptinventorynumber` on line 0).

## Dynamic mode

1. `rec.selectNewLine({ sublistId: 'item' })`, `setCurrentSublistValue` for `item` and `quantity`.
2. `const subrec = rec.getCurrentSublistSubrecord({ sublistId: 'item', fieldId: 'inventorydetail' })`.
3. `subrec.selectNewLine({ sublistId: 'inventoryassignment' })`, `setCurrentSublistValue`, then `subrec.commitLine({ sublistId: 'inventoryassignment' })`.
4. `rec.commitLine({ sublistId: 'item' })`, then `rec.save()`.

To edit an existing line in dynamic mode: `rec.selectLine`, `getCurrentSublistSubrecord`, edit, commit the subrecord line, commit the parent line, save.

## Removing the subrecord

- Standard mode: `rec.removeSublistSubrecord({ sublistId, fieldId, line })`.
- Dynamic mode: `selectLine`, `hasCurrentSublistSubrecord`, `removeCurrentSublistSubrecord({ sublistId, fieldId })`, `commitLine`.

## Before running

- Lot and serial tracking needs Advanced Bin / Numbered Inventory Management (Setup > Company > Enable Features, Items & Inventory subtab).
- Use a lot number unique to your test. Replace all ids with ids from your sandbox.

## Checks to do in your account

- Assigned quantity should add up to the line quantity. The error raised when it does not was not looked up. Read it from the Execution Log.
- Replacing existing assignments: removing the old `inventoryassignment` lines first, in reverse order, then inserting. The `removeLine` call on a subrecord sublist is expected to behave like any sublist but was not confirmed on a page for subrecords.
- Whether reading `getSublistSubrecord` on a line with no inventory detail creates one. Check the result on an item that is not lot or serial tracked.
