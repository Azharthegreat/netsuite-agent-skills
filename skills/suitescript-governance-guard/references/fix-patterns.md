# Fix patterns

Named rewrites for the hot spots the report flags. Each one shows the code before and after and the unit arithmetic, using the costs in `references/unit-costs.md`. Apply the smallest pattern that brings the entry point under its limit, then rerun the script and show both sets of numbers.

| Pattern | Use when | Finding |
|---|---|---|
| 1. lookupFields | A record is loaded only to read a few body fields | GOV001 |
| 2. submitFields | A record is loaded, a few body fields are set, and it is saved | GOV002 |
| 3. Hoist the search | The same search or lookup runs on every pass with the same input | GOV003 |
| 4. Build a lookup map | Every pass needs data about a different record | GOV001, GOV003 |
| 5. Paged search | The result count can pass 4,000, or 1,000 for one `getRange` | GOV006 |
| 6. Check remaining usage | A Scheduled script loop makes governed calls | GOV005 |
| 7. Rescheduling | A Scheduled script cannot finish in 10,000 units | GOV005 |
| 8. Map/Reduce hand-off | The per-row work cannot be made cheap enough for the entry point | FAIL with no cheaper rewrite, GOV004 |

## 1. lookupFields in place of a load used only for reads

Before, 5 units for each line on an item, 10 on a transaction:

```javascript
const item = record.load({ type: record.Type.INVENTORY_ITEM, id: itemId });
const weight = item.getValue({ fieldId: 'weight' });
```

After, 1 unit:

```javascript
const fields = search.lookupFields({
    type: search.Type.ITEM,
    id: itemId,
    columns: ['weight']
});
const weight = fields.weight;
```

Check before applying:

- `lookupFields` reads body fields and joined fields. It cannot read sublist lines. If the code calls `getSublistValue` or `getLineCount` on the record, this pattern does not apply.
- The return shape differs from `getValue`. A select field comes back as an array of objects with `value` and `text`, so `fields.subsidiary[0].value` replaces `rec.getValue('subsidiary')`. A checkbox comes back as a boolean. Adjust every read.
- If the lookup is still inside a loop, it still costs 1 unit on every pass. For hundreds of rows prefer pattern 3 or 4.

## 2. submitFields in place of load, set, save

Before, 30 units on a transaction (10 load, 20 save), 15 on other records, 6 on custom records:

```javascript
const customer = record.load({ type: record.Type.CUSTOMER, id: customerId });
customer.setValue({ fieldId: 'custentity_needs_sync', value: false });
customer.setValue({ fieldId: 'custentity_last_sync', value: new Date() });
customer.save();
```

After, 10, 5 or 2 units, one third of the original:

```javascript
record.submitFields({
    type: record.Type.CUSTOMER,
    id: customerId,
    values: {
        custentity_needs_sync: false,
        custentity_last_sync: new Date()
    },
    options: { enableSourcing: false, ignoreMandatoryFields: true }
});
```

Check before applying:

- `submitFields` writes body fields only. Sublist lines and subrecords need the load and save.
- The N/record help limits it to body fields that support inline editing. Verify the fields you write against that help topic and test the call in sandbox.
- The `options` shown change behaviour: with `enableSourcing: false` dependent fields are not re-sourced. Match what the original `save` did. If the original called `save()` with no options, start with no options here.
- User Event scripts and workflows on the record still fire on a `submitFields` write. In those scripts `context.type` is `xedit` and `context.newRecord` holds only the submitted fields, which breaks code that assumes a full record.

## 3. Hoist the search out of the loop

A call that gets the same input on every pass belongs before the loop.

Before, 1 unit on every line for the same customer:

```javascript
for (let i = 0; i < lineCount; i++) {
    const customer = search.lookupFields({
        type: search.Type.CUSTOMER,
        id: customerId,
        columns: ['custentity_ship_priority']
    });
    // use customer.custentity_ship_priority
}
```

After, 1 unit in total:

```javascript
const customer = search.lookupFields({
    type: search.Type.CUSTOMER,
    id: customerId,
    columns: ['custentity_ship_priority']
});
for (let i = 0; i < lineCount; i++) {
    // use customer.custentity_ship_priority
}
```

The report shows this as the row moving from "per iteration" to "fixed". The same move applies to `search.load`, `config.load`, `file.load` and any record load whose id does not change inside the loop.

## 4. Build a lookup map with one search

When every pass needs a different record, collect the ids first, run one search, and read from a map.

Before, 5 units for each line:

```javascript
for (let i = 0; i < lineCount; i++) {
    const itemId = order.getSublistValue({ sublistId: 'item', fieldId: 'item', line: i });
    const item = record.load({ type: record.Type.INVENTORY_ITEM, id: itemId });
    total += Number(item.getValue({ fieldId: 'weight' })) || 0;
}
```

After, 10 units in total for up to 4,000 distinct items:

```javascript
const itemIds = [];
for (let i = 0; i < lineCount; i++) {
    itemIds.push(order.getSublistValue({ sublistId: 'item', fieldId: 'item', line: i }));
}

const weightByItem = {};
if (itemIds.length > 0) {
    search.create({
        type: search.Type.ITEM,
        filters: [['internalid', 'anyof', itemIds]],
        columns: ['weight']
    }).run().each((result) => {
        weightByItem[result.id] = Number(result.getValue({ name: 'weight' })) || 0;
        return true;
    });
}

for (let i = 0; i < lineCount; i++) {
    const itemId = order.getSublistValue({ sublistId: 'item', fieldId: 'item', line: i });
    total += weightByItem[itemId] || 0;
}
```

Check before applying:

- Guard the empty list, as the `if` above does. Do not run the search with an empty `anyof` list.
- `each` stops at 4,000 results (verify against the N/search help). If the id list can be longer, use pattern 5 to read the results.
- A search returns one row for each match. If a join can produce several rows for one id, decide which row wins before filling the map.
- This is what `fixtures/ue_so_lines_fixed.js` does. The sample goes from 8 units on each line to 2, and from 121 safe lines to 479.

## 5. Paged search for large result sets

Before, results past 4,000 are silently skipped:

```javascript
search.load({ id: 'customsearch_open_bills' }).run().each((result) => {
    ids.push(result.id);
    return true;
});
```

After, 5 units for `runPaged` and 5 for each page of up to 1,000 rows:

```javascript
const ids = [];
const paged = search.load({ id: 'customsearch_open_bills' }).runPaged({ pageSize: 1000 });
paged.pageRanges.forEach((range) => {
    const page = paged.fetch({ index: range.index });
    page.data.forEach((result) => {
        ids.push(result.id);
    });
});

ids.forEach((id) => {
    // governed work for one row
});
```

Notes:

- Collect the rows first, then do the governed work in a single loop, as shown. Governed work placed inside `page.data.forEach` is counted the same way, per iteration, because all pages together hold the assumed rows.
- Give the search a sort order. The N/search help warns that a paged search without one can repeat or miss rows.
- Reading 10,000 rows this way costs 5 for `search.load`, 5 for `runPaged` and 10 x 5 for the pages: 60 units. The row work is what needs the budget.
- For SuiteQL, `query.runSuiteQLPaged` plays the same role at 10 units.

What the rerun shows: `search.load` and `Search.runPaged` as fixed, `PagedData.fetch` as "per page of 1,000", and the row work as per iteration. The summary reads `2 + 5 per page of 1,000` for a 2 unit row write. Against the `each` version the total goes up by 5 for `runPaged` and 5 for each page, less the 10 for `each`. With a 2 unit write on 3,000 rows that is 6,015 before and 6,025 after. The reason to apply the pattern is the 4,000 row cap, not the units. Leave `pageSize` as a number or a constant declared once: a page size the tool cannot read is assumed to be 50 and the row is marked ASSUMED.

## 6. Check remaining usage inside long loops

A Scheduled script gets 10,000 units and does not yield by itself. A loop with governed calls and no check is what GOV005 flags.

```javascript
const script = runtime.getCurrentScript();
const UNITS_PER_ROW = 30;      // from the report: per iteration units for this loop
const RESERVE = 100;           // room for the reschedule call and final logging

for (let i = 0; i < ids.length; i++) {
    if (script.getRemainingUsage() < UNITS_PER_ROW + RESERVE) {
        log.audit({ title: 'stopping early', details: 'next index ' + i });
        break;
    }
    processRow(ids[i]);
}
```

- Take `UNITS_PER_ROW` from the "per iteration" figure in the report, and round up.
- `getRemainingUsage` costs nothing.
- What the rerun shows: the per iteration figure does not change, because the guard adds no governed call. GOV005 is no longer raised for that loop, and the entry point gains a "Usage guard" line that names the loop. The verdict still describes doing every row in one run, so a FAIL can remain. With the guard in place, a run that would have thrown stops early instead.
- Breaking out of the loop only avoids the error. Unless something picks the work up again, the remaining rows are skipped. Combine this with pattern 7 or 8.
- The check works in any script type. In a User Event script it lets the code stop cleanly and log what it skipped, which is better than a half-processed record, but it does not finish the job.

## 7. Rescheduling a Scheduled script

When the loop stops early, hand the rest to a new execution. Submitting the task costs 20 units, which is why the reserve above exists.

```javascript
const reschedule = (nextIndex) => {
    const script = runtime.getCurrentScript();
    task.create({
        taskType: task.TaskType.SCHEDULED_SCRIPT,
        scriptId: script.id,
        deploymentId: script.deploymentId,
        params: { custscript_resume_index: nextIndex }
    }).submit();
};
```

- Call `reschedule(i)` inside the guard from pattern 6, just before the `break`. What the rerun shows: the `Task.submit` row is counted as fixed, 20 units once, with the detail "runs once: inside a remaining-usage guard that leaves the loop". The per iteration figure stays the cost of the row work. If the same call sits in the loop outside such a guard, it is charged on every pass.
- The script needs a way to know where to resume: a script parameter as shown, or a processed flag on each record so the search no longer returns finished rows. A flag on the record survives failures better than an index.
- Whether a deployment can queue itself while it is running depends on the deployment setup. Test the hand-off in sandbox and read the N/task help for the errors `submit` can throw.
- If you are writing this pattern from scratch, Map/Reduce is usually the better choice. It yields without any of this code.

## 8. Map/Reduce hand-off

When the per-row work is expensive and the row count has no ceiling, move the work out of the User Event, Suitelet or RESTlet. The entry point only starts a Map/Reduce task (20 units) and returns.

In the User Event:

```javascript
const afterSubmit = (context) => {
    task.create({
        taskType: task.TaskType.MAP_REDUCE,
        scriptId: 'customscript_line_audit_mr',
        deploymentId: 'customdeploy_line_audit_mr',
        params: { custscript_audit_order_id: context.newRecord.id }
    }).submit();
};
```

In the Map/Reduce script, each line gets its own `map` invocation with 1,000 units:

```javascript
const getInputData = () => {
    const orderId = runtime.getCurrentScript().getParameter({ name: 'custscript_audit_order_id' });
    return search.create({
        type: search.Type.SALES_ORDER,
        filters: [['internalid', 'anyof', orderId], 'AND', ['mainline', 'is', 'F']],
        columns: ['item', 'quantity', 'custcol_line_audit']
    });
};

const map = (context) => {
    const line = JSON.parse(context.value);
    // governed work for one line: budget 1,000 units for this function
};
```

What changes for the user:

- The work is no longer finished when the record save returns. Anything that reads the result straight after the save has to cope with that.
- A deployment that is already running cannot be submitted again. Either give the script several deployments or collect work in a queue record that one run drains. Read the N/task help for the error thrown in that case.
- Errors surface in `summarize`, not on the user's screen. Log them and notify someone.
- The script IDs and parameter names above are placeholders. Use the ones from your account.

## Choosing between patterns

1. Is the governed call reading or writing the same record on every pass? Hoist it (pattern 3).
2. Is it reading a few body fields of a different record on every pass? One search and a map (pattern 4). For a handful of rows, `lookupFields` (pattern 1) is enough.
3. Is it writing a few body fields? `submitFields` (pattern 2).
4. Is the per-row write unavoidable (a transform, a create, a save with sublist changes)? Work out `floor((limit - fixed) / per iteration)`. If production can pass that count, move the work to Map/Reduce (pattern 8).
5. Is this a Scheduled script? Add the usage check (pattern 6) and either reschedule (pattern 7) or convert to Map/Reduce.

## Worked example: the sample fixture

`fixtures/ue_so_lines.js`, User Event `afterSubmit`, limit 1,000:

| | Fixed | Per line | Safe lines | Units at 400 lines |
|---|---:|---:|---:|---:|
| Before | 30 | 8 | 121 | 3,230 (FAIL) |
| After patterns 3 and 4 | 41 | 2 | 479 | 841 (WARN, 84 percent) |

The fixed cost went up by 11 (one hoisted lookup, one `each`) and the cost for each line went down by 6. The remaining 2 units on each line are a `submitFields` on a custom record, a write that has to happen once for each line. At 400 lines the rewrite fits, with a warning because it uses more than 70 percent of the limit. If orders can pass 479 lines, the next step is pattern 8.
