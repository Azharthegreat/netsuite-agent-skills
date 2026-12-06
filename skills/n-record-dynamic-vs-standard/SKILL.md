---
name: n-record-dynamic-vs-standard
description: Chooses and fixes standard versus dynamic mode in SuiteScript 2.1 N/record. Covers record.create, load, copy and transform with isDynamic true or false, field setting order and sourcing, defaultValues, the sublist APIs for each mode (setSublistValue versus selectNewLine, setCurrentSublistValue and commitLine), why User Event newRecord is always standard mode, and the errors each mode throws such as SSS_INVALID_API_USAGE and SSS_INVALID_SUBLIST_OPERATION. Use when a field value gets overwritten after setValue, a sublist line is not saved, getText throws, or a script mixes the two API families.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# N/record: Dynamic vs Standard Mode

One argument, `isDynamic`, decides which half of the Record API a script may use. Standard mode (the default) postpones sourcing, calculation and validation until `save`. Dynamic mode runs them as each value is set, like the UI. Call a dynamic-only method on a standard record, or the reverse, and the line is silently not what you meant or an error is thrown. This skill picks the mode, orders the field writes, and keeps the sublist calls in one family.

## When to use
- A value set with `setValue` is changed by a later `setValue` (customer overwrote terms, item overwrote rate).
- Sublist lines are created but missing after save, or a line is committed twice.
- `SSS_INVALID_API_USAGE`, `SSS_INVALID_SUBLIST_OPERATION` or `INVALID_FLD_VALUE` is thrown.
- A User Event script needs to edit `context.newRecord`.
- A script reads `getText` and it fails on a new record.
- Someone asks whether to use `isDynamic: true` for a script that creates or edits transactions.

## Workflow
1. **Name the record and the caller.** Server or client script, which script type, create or edit, body fields only or sublist lines. `context.newRecord` and `context.oldRecord` in a User Event are always standard mode. A record you create or load yourself takes `isDynamic` (default `false`).
2. **Choose the mode.** Standard when you set explicit values and read-only work (Oracle's FAQ: standard is usually faster). Dynamic when later values depend on earlier ones through sourcing (customer to terms, item to rate and description), or when you must copy UI behaviour. Check the NetSuite UI first to see which fields depend on which.
3. **Use one API family per record.** Standard: `setValue`, `insertLine`, `setSublistValue`, `setSublistText`, `getSublistSubrecord`. Dynamic: `selectNewLine` or `selectLine`, `setCurrentSublistValue`, `commitLine`, `getCurrentSublistSubrecord`. Both: `getLineCount`, `getSublistValue`, `removeLine`, `findSublistLineWithValue`. Table in `references/api-by-mode.md`.
4. **Order the body fields.** Dynamic: set the driving field first, then fields it would otherwise overwrite. Oracle's example: on an invoice set `entity` before `terms`, since setting the customer can overwrite terms. Standard: order mostly does not matter, NetSuite processes values in the right order at save.
5. **Set `defaultValues` at create.** `record.create({ type, isDynamic, defaultValues: { entity: 87 } })` gives the record its initial values, which some types need. If a default value is rejected for a field, set it with `setValue` instead (community reports, verify in your account).
6. **Write the lines.** Standard: `insertLine` at an index, then `setSublistValue` per field with `line`. Dynamic: `selectNewLine`, `setCurrentSublistValue` per field, `commitLine` for every line. A dynamic line that is not committed is not part of the record.
7. **Save and check.** `save()` returns the internal id. In standard mode, `enableSourcing: true` sources dependent fields for empty fields. In dynamic mode that option is ignored because sourcing already ran. In standard mode you must save and reload to see sourced and calculated values.
8. **Catch and log.** Log `e.name` and `e.message` with the record type and id. Do not retry blind.
9. **Test in sandbox.** Record writes need approval in production. Create a test record in sandbox, reload it, and compare it with one made in the UI.

## Rules
- Defaults: `record.create`, `copy`, `load` and `transform` all run in standard mode unless `isDynamic: true`. Check a record with `Record.isDynamic` (server and client) or `CurrentRecord.isDynamic` (client).
- `setSublistValue` and `setSublistText` are standard mode only. `selectLine`, `selectNewLine`, `setCurrentSublistValue` and `commitLine` are dynamic mode only. `insertLine`, `removeLine`, `getLineCount` and `findSublistLineWithValue` work in both.
- Line indexing starts at 0 in SuiteScript 2.x.
- User Event `newRecord` and `oldRecord` are standard mode. With them `getText` can throw `SSS_INVALID_API_USAGE`: on a new record when you call `getText` on a field before `setText` on it, and on an existing or copied record when you call `setValue` on a field and then `getText` on the same field. Read `getValue`, or set with `setText`.
- Dynamic mode: `getText` works without limitation. Standard mode: `getText` only for fields you set with `setText`, or on loaded or copied records for fields you have not changed with `setValue`.
- Editing a sublist line triggers line validation. If validation fails the script fails (Oracle's example: editing a closed catch-up period).
- `setValue` value types must match the field: string for text and radio, boolean for checkbox, `Date` for date fields, number for integer, float, currency and percent, array for multi-select. A mismatch throws `INVALID_FLD_VALUE`. Rate and rate high precision take `setText` with a `%` string.
- `ignoreFieldChange: true` on `setValue` or `setCurrentSublistValue` skips the field change and its secondary events. It also skips what the change would have sourced. Use it deliberately, not as a habit.
- `ignoreMandatoryFields: true` on `save` skips required-field checks. Oracle says use it mostly in scheduled scripts, not User Event scripts.
- Maximum 10,000 lines on a record's sublist (stated on the `record.load` page).
- Governance: `record.create`, `load`, `copy`, `transform` cost 10 (transaction), 2 (custom), 5 (other). `Record.save` costs 20, 4, 10. `setValue`, line methods and `getLineCount` cost nothing.
- Do not edit a record in a User Event `beforeSubmit` by loading and saving the same record. Set values on `context.newRecord`. Use `record.submitFields` from `afterSubmit` for a different record.

## Output
1. The chosen mode per record, with the reason in one line.
2. The code using one API family, with field order stated.
3. The errors expected if the family is mixed, and the fix.
4. A sandbox test: create, reload, compare with a UI-made record, check lines and the sourced fields.
5. Anything not verified.

## Example
Request: "Our script creates a sales order from a form, but the terms are always the customer default and the rate is zero on some items."

Answer shape: the script is in standard mode, so sourcing waits for `save` and `enableSourcing` was left at its default. Either create the order with `isDynamic: true` and set `entity` first, then use `selectNewLine`, `setCurrentSublistValue` for `item`, `quantity`, then `commitLine` (see `templates/create-record-both-modes.js`), or stay in standard mode, set `terms` and the rate explicitly, and pass `enableSourcing: true` on save. Choose dynamic if prices must follow NetSuite pricing, standard if the script owns every value. Test one order each way in sandbox and compare with an order entered by hand.
