# Scripting the Inventory Detail subrecord (SuiteScript 2.1)

Sources: Oracle's sublist subrecord example (purchase order), body field subrecord example (assembly build), updating a sublist subrecord, and the SOAP Inventory Detail page.

## Prerequisites

- Advanced Bin / Numbered Inventory Management on (Setup > Company > Enable Features, Items & Inventory).
- Item is lot numbered or serialized.
- `receiptinventorynumber`: Oracle's example says to use a unique value but gives no scope. Inventory numbers are per item. A new serial number must not already exist for the item. A lot number the item already has adds to that lot (verify in your account).
- Server script. Oracle also lists the inventory detail record as scriptable in client scripts. Verify the pattern you need in a client context before relying on it.

## IDs

| What | Id |
|---|---|
| Subrecord field on an item line | `inventorydetail` (sublist `item`) |
| Subrecord field on a body (Assembly Build) | `inventorydetail` |
| Assignment sublist inside the subrecord | `inventoryassignment` |
| Inbound number | `receiptinventorynumber` |
| Outbound number | `issueinventorynumber` |
| Quantity | `quantity` |

The SOAP page also lists `binNumber`, `toBinNumber`, `expirationDate` and `quantityAvailable` on the assignment. Script ids are normally lowercase versions (`binnumber`, `tobinnumber`, `expirationdate`). The pages used do not show those lowercase ids in a SuiteScript sample, and `inventorystatus` is not in the SOAP list. Confirm all of them in the Records Browser for your account version.

## Inbound, standard mode (from Oracle's purchase order example)

```javascript
const rec = record.create({ type: record.Type.PURCHASE_ORDER, isDynamic: false });
rec.setValue({ fieldId: 'entity', value: 2 });          // placeholder vendor id
rec.setValue({ fieldId: 'location', value: 2 });         // placeholder location id
rec.insertLine({ sublistId: 'item', line: 0 });
rec.setSublistValue({ sublistId: 'item', fieldId: 'item', line: 0, value: 7 });     // lot item
rec.setSublistValue({ sublistId: 'item', fieldId: 'quantity', line: 0, value: 1 });

const subrec = rec.getSublistSubrecord({ sublistId: 'item', line: 0, fieldId: 'inventorydetail' });
subrec.insertLine({ sublistId: 'inventoryassignment', line: 0 });
subrec.setSublistValue({ sublistId: 'inventoryassignment', fieldId: 'quantity', line: 0, value: 1 });
subrec.setSublistValue({ sublistId: 'inventoryassignment', fieldId: 'receiptinventorynumber', line: 0, value: 'LOT-EXAMPLE-001' });
rec.save();   // the subrecord does not need its own save
```

## Inbound, dynamic mode

```javascript
rec.selectNewLine({ sublistId: 'item' });
rec.setCurrentSublistValue({ sublistId: 'item', fieldId: 'item', value: 299 });
rec.setCurrentSublistValue({ sublistId: 'item', fieldId: 'quantity', value: 1 });

const subrec = rec.getCurrentSublistSubrecord({ sublistId: 'item', fieldId: 'inventorydetail' });
subrec.selectNewLine({ sublistId: 'inventoryassignment' });
subrec.setCurrentSublistValue({ sublistId: 'inventoryassignment', fieldId: 'quantity', value: 1 });
subrec.setCurrentSublistValue({ sublistId: 'inventoryassignment', fieldId: 'receiptinventorynumber', value: 'LOT-EXAMPLE-001' });
subrec.commitLine({ sublistId: 'inventoryassignment' });   // commit assignment first
rec.commitLine({ sublistId: 'item' });                      // then the item line
rec.save();
```

## Editing an existing line

- Dynamic: load, `selectLine` the item line, `getCurrentSublistSubrecord`, change assignment lines with `selectLine`, `setCurrentSublistValue`, `commitLine`, then `commitLine` on the item line, then save.
- Standard: load, `getSublistSubrecord({ sublistId, fieldId, line })`, `setSublistValue` on the assignment, save.

## Body field subrecord (Assembly Build)

```javascript
const subrec = rec.getSubrecord({ fieldId: 'inventorydetail' });
subrec.selectNewLine({ sublistId: 'inventoryassignment' });
subrec.setCurrentSublistValue({ sublistId: 'inventoryassignment', fieldId: 'receiptinventorynumber', value: 'LOT-EXAMPLE-002' });
subrec.setCurrentSublistValue({ sublistId: 'inventoryassignment', fieldId: 'quantity', value: 1 });
subrec.commitLine({ sublistId: 'inventoryassignment' });
```

## Outbound

Use `issueinventorynumber` to pick numbers that already exist (item fulfillment, negative adjustment, inventory status change). It is a select field (Records Browser: Inventory Detail, `inventoryassignment` sublist). The value is the internal id of the Inventory Number record (`inventorynumber`), not the lot or serial text. Look the id up by item and number, then set it:

```javascript
// search loaded as N/search
const findInventoryNumberId = (itemId, numberText) => {
    const hits = search.create({
        type: search.Type.INVENTORY_NUMBER,
        filters: [['item', 'anyof', itemId], 'AND', ['inventorynumber', 'is', numberText]],
        columns: ['internalid']
    }).run().getRange({ start: 0, end: 2 });
    if (hits.length !== 1) throw new Error('Expected one inventory number for ' + numberText + ', found ' + hits.length);
    return Number(hits[0].id);
};

const fulfillmentLineItem = rec.getSublistValue({ sublistId: 'item', fieldId: 'item', line: 0 });
const subrec = rec.getSublistSubrecord({ sublistId: 'item', line: 0, fieldId: 'inventorydetail' });
subrec.insertLine({ sublistId: 'inventoryassignment', line: 0 });
subrec.setSublistValue({ sublistId: 'inventoryassignment', fieldId: 'issueinventorynumber', line: 0,
    value: findInventoryNumberId(fulfillmentLineItem, 'LOT-EXAMPLE-001') });
subrec.setSublistValue({ sublistId: 'inventoryassignment', fieldId: 'quantity', line: 0, value: 1 });
```

The same lot text can exist for different items, so always filter by item. Passing the text instead of the id fails; community threads report "Invalid issueinventorynumber reference key". On a transaction transformed from an order (item fulfillment from a sales order), check whether the line already carries an assignment before inserting another.

## Rules that bite

- Never set both receipt and issue fields in one script.
- The quantities on the assignment lines must match the item line quantity.
- Do not read or write the subrecord outside its parent record.
- `replaceAll` on the SOAP subrecord defaults to false: false means an update is attempted, true deletes and re-adds. The SuiteScript equivalent when a script runs twice on the same line is not covered by the pages used. Test a re-run in sandbox before deploying.
- Governance: loading and saving a transaction costs units like any record. Budget by script type (see the `suitescript-governance-guard` skill).
- Bulk creation of inventory numbers belongs in a Map/Reduce script (see `suitescript-mapreduce-builder`), with a sandbox run first.
