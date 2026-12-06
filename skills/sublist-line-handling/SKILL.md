---
name: sublist-line-handling
description: Handles sublist lines safely in SuiteScript 2.1: getLineCount loops, findSublistLineWithValue, insertLine, removeLine in reverse order, editing item lines on a sales order, line identifiers (line index versus line id versus lineuniquekey), and inventory detail subrecords on lines in standard and dynamic mode. Use when removing lines skips or deletes the wrong ones, an edited order line throws a validation error, a script finds only the first matching item, or inventory detail on an item line will not save.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Sublist Line Handling

A line index is only the line's position at that moment. Remove line 2 and line 3 becomes line 2. Insert at 0 and every line moves down. Scripts that loop forward and remove, find the first match when three exist, or remember an index across a save all go wrong in the same quiet way: the wrong line is changed and no error appears. This skill finds lines by what they are, edits from the end, and keeps subrecords (inventory detail) in step with their line.

## When to use
- A script removes lines in a loop and some are left, or the wrong ones go.
- Only the first of several lines with the same item is updated.
- Editing a sales order line throws a validation error, or a fulfilled or billed line cannot change.
- A line has to be identified after other lines were added or removed.
- An item line needs inventory detail (lot or serial numbers) from script.

## Workflow
1. **Inspect the record and sublist.** Record type, sublist id (for example `item`), standard or dynamic mode (see `n-record-dynamic-vs-standard`), and which fields exist in the Records Browser. Read `getLineCount({ sublistId })` first. Line indexing starts at 0.
2. **Identify lines by data, not memory.** To find one line: `findSublistLineWithValue({ sublistId, fieldId, value })` returns the first match or `-1`. To find all matches: loop `0` to `count - 1` and compare `getSublistValue`. Compare as strings, because ids can arrive as numbers or strings.
3. **Check state before editing.** On a transaction line, read the fields that show it is already in use (quantity fulfilled, quantity billed, closed flag) and skip or report such lines. Confirm those field ids in the Records Browser for the record type (verify in your account).
4. **Collect first, then change.** Build a list of target indexes in one pass. Do not remove or insert while scanning.
5. **Remove from the end.** Sort the collected indexes descending and call `removeLine({ sublistId, line })` for each. Removing a high index never moves a lower one. Re-read `getLineCount` afterwards and check it equals the old count minus the number removed.
6. **Insert with care.** `insertLine({ sublistId, line })` moves every later line down by one and raises the count. Insert from the highest target index to the lowest, or insert at the end with `line = getLineCount()`.
7. **Edit values in the right family.** Standard: `setSublistValue({ sublistId, fieldId, line, value })`. Dynamic: `selectLine`, `setCurrentSublistValue`, `commitLine`. Line edits run line validation, and a failed validation fails the script (Oracle's warning on the setter pages).
8. **Handle subrecords with the line.** Inventory detail is a subrecord reached through the line's `inventorydetail` field. Standard mode: `getSublistSubrecord({ sublistId: 'item', fieldId: 'inventorydetail', line })`. Dynamic mode: `selectLine`, then `getCurrentSublistSubrecord`, edit it, `commitLine` on the subrecord's sublist, then `commitLine` on the parent line. The subrecord is not saved on its own: save the parent record. See `references/inventory-detail.md`.
9. **Save once, then verify.** One `save()` per record. Reload the record in a sandbox and compare line count, key fields and the inventory assignments against the intended result. Saving an order in production needs the user's approval.

## Rules
- `getLineCount`, `findSublistLineWithValue`, `getSublistValue`, `insertLine` and `removeLine` work in both modes and cost no units. The record load and save around them cost 10 and 20 units for a transaction, so edit many lines in one load and one save.
- `findSublistLineWithValue` returns only the first match and `-1` when none. Its `value` option is optional, so an undefined variable can match something unexpected. Check the value before calling.
- `removeLine` takes `sublistId`, `line`, optional `ignoreRecalc` and optional `lineInstanceId`. `ignoreRecalc: true` skips scripting recalculation. Use it for a batch of removals, then make sure totals are right before saving (verify in your account).
- `insertLine` errors with `SSS_INVALID_SUBLIST_OPERATION` when an argument is invalid or the sublist is not editable. `removeLine` throws the same code.
- A line identifier that survives other edits is not in the Record method pages Oracle publishes. The item sublist on many transactions exposes line ids and a `lineuniquekey` value, and searches expose a unique key on transaction lines, but community threads report that the key can change and that the search value may not equal the record's line id. Treat both as unverified in your account. Test: read the id, reorder or remove another line, save, reload and compare.
- Use the index only inside one load and save cycle. Across scripts or sessions, find the line again by item, a custom line field, or a verified id.
- A User Event `context.newRecord` is in standard mode, so the standard family (`setSublistValue`, `getSublistSubrecord`) is the one to use there.
- Inventory detail field ids on `inventoryassignment` lines: `receiptinventorynumber` to add a lot or serial as text (purchase orders and other transactions that add stock), `issueinventorynumber` to pick existing numbers (sales orders, item fulfillments). `issueinventorynumber` is a select field: pass the internal id of the inventory number record, not the lot text (verify in your account). Do not set both in one script (Oracle's example page). Requires the Advanced Bin / Numbered Inventory Management feature for lot and serial items.
- Do not edit a fulfilled, billed or closed line to "fix" data without the user's approval. Report it instead.
- Maximum 10,000 lines on a record sublist (Oracle's `record.load` page).

## Output
1. The line-finding and edit code, built from `templates/sublist-helpers.js`.
2. The order of operations: collect, remove descending, then insert or edit.
3. Expected line count before and after.
4. The state fields checked and what happens to lines that fail the check.
5. A sandbox test plan and anything not verified.

## Example
Request: "Remove every line with item 4567 from this sales order and set the memo on the others."

Answer shape: load the order in standard mode (10 units), collect indexes where `item` equals `'4567'` (string compare), skip any with a fulfilled or billed quantity and report them, call `removeLine` from the highest index to the lowest, set the memo with `setSublistValue` using indexes read after the removals, and save once (20 units). Expected count is old minus removed. Tell the user the order is saved only after approval in production, and that the `lineuniquekey` was not used because its stability is unverified.
