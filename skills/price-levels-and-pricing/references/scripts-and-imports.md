# Setting prices by script and import

Writes to item prices affect every future order. Run in a sandbox. Ask before running in production.

## Item pricing sublist (SuiteScript 2.1)

From Oracle's "Pricing Sublist / Pricing Matrix":

- The sublist is a matrix. Rows are price levels, columns are quantity levels.
- Sublist id: `price`. With Multiple Currencies on: `price` plus the currency internal id, for example `price1`, `price2`. Find currency ids at Lists > Accounting > Currencies.
- Matrix field: `price`. Sublist fields: `discount`, `pricelevel`, `currency` (hidden, scriptable with Multiple Currencies). Body fields: `quantitypricingschedule`, `overallquantitypricingtype`, `usemarginalrates`, `pricinggroup`.
- If none of MULTICURRENCY, MULTIPRICE, QUANTITYPRICING is on, there is no Pricing sublist. Use the body field `rate` (Sales Price).
- Feature check: `runtime.isFeatureInEffect({ feature: 'MULTIPRICE' })`.
- Matrix APIs: `getMatrixHeaderValue`, `getMatrixSublistValue`, `setMatrixSublistValue`, `setCurrentMatrixSublistValue`, `findMatrixSublistLineWithValue`.
- Records with the sublist: inventory, lot numbered, serialized, assembly, kit, gift certificate items.

Pattern (select line, set cell, commit):

```javascript
/**
 * @NApiVersion 2.1
 * @NScriptType ScheduledScript
 */
define(['N/record'], (record) => {
    const execute = () => {
        const item = record.load({
            type: record.Type.INVENTORY_ITEM,
            id: 123,                 // placeholder
            isDynamic: true
        });
        const sublistId = 'price1';  // currency-specific id when Multiple Currencies is on
        item.selectLine({ sublistId, line: 1 });   // price level row, as in Oracle's sample. Verify the index base
        item.setCurrentMatrixSublistValue({
            sublistId,
            fieldId: 'price',
            column: 1,               // quantity level
            value: 100
        });
        item.commitLine({ sublistId });
        // item.save() is a write. Remove the comment only after a sandbox test and a yes from the user.
    };
    return { execute };
});
```

Oracle's own sample mixes variable names and leaves variables undefined. Treat it as a pattern. It passes 1 for both `line` and `column`, and describes row 2 as the second price level, while other SuiteScript 2.x sublist calls count lines from 0. Oracle does not state the index base for the price matrix, so read the cell back with `getMatrixSublistValue` on a sandbox item and confirm which level and quantity column you hit before saving.

## Transaction lines

Not verified from the pages read for this skill: the transaction line fields for price level (`price`) and rate (`rate`), and the internal id used for the Custom price level (commonly -1). Check the SuiteScript Records Browser for the transaction type before relying on them. Setting `rate` without setting a price level can leave the line on its previous level.

## Customer pricing by script

The Item Pricing and Group Pricing subtabs are sublists on the customer record. Ids for these sublists were not verified. Look them up in the Records Browser.

## Imports and mass changes

- Mass Update: Item Prices and Purchase Prices exists for bulk edits (Oracle Item Pricing chapter).
- Swapping Prices Between Price Levels exists as a feature (same chapter).
- CSV import: use Setup > Import/Export > Import CSV Records > Item records, map price level columns in the Import Assistant, and import five rows into a sandbox first. Column names for price levels and currencies were not verified here.
- Multiple currencies: prices are per currency and per level. An import that fills only the base currency leaves the other cells empty.
- After import, verify with a draft sales order line, not just the item record.
