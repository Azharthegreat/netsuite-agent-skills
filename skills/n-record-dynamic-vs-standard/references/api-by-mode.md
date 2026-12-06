# Record API by mode

From Oracle's method pages and "SuiteScript 2.1 Standard and Dynamic Record Modes". Line indexing starts at 0.

## Sublist and line methods

| Task | Standard mode | Dynamic mode | Both modes |
|---|---|---|---|
| Count lines | | | `getLineCount({ sublistId })` |
| Read a line field | | | `getSublistValue({ sublistId, fieldId, line })` |
| Find a line by value | | | `findSublistLineWithValue({ sublistId, fieldId, value })` returns index or -1 |
| Insert a line at an index | `insertLine({ sublistId, line })` then `setSublistValue` | `insertLine`, then `setCurrentSublistValue`, then `commitLine` (Oracle's `insertLine` example) | `insertLine` |
| Add a line at the end | `insertLine` at `getLineCount()` | `selectNewLine`, set values, `commitLine` | |
| Set a line field | `setSublistValue({ sublistId, fieldId, line, value })` | `selectLine`, `setCurrentSublistValue`, `commitLine` | |
| Set a line field by text | `setSublistText` | `setCurrentSublistText` | |
| Remove a line | | | `removeLine({ sublistId, line, ignoreRecalc })` |
| Select an existing line | | `selectLine({ sublistId, line })` | |
| Get a line's subrecord | `getSublistSubrecord({ sublistId, fieldId, line })` | `selectLine`, then `getCurrentSublistSubrecord({ sublistId, fieldId })` | |
| Remove a line's subrecord | `removeSublistSubrecord` | `selectLine`, `removeCurrentSublistSubrecord`, `commitLine` | |

Notes: `insertLine` moves all later lines down by one, so the line count rises. `ignoreRecalc: true` on `insertLine`, `commitLine` and `removeLine` skips scripting recalculation.

## Body fields

`setValue`, `getValue`, `setText`, `getText` exist in both modes. Differences:

- Standard: sourcing and validation run at `save`. Order of `setValue` calls usually does not matter.
- Dynamic: sourcing and validation run on each set. Order matters.
- `getText` rules differ (see SKILL.md Rules).

## Errors

| Error | Where | Meaning |
|---|---|---|
| `SSS_INVALID_API_USAGE` | `getText` on User Event `newRecord` | Called before `setText`, or after `setValue` on the same field |
| `SSS_INVALID_SUBLIST_OPERATION` | `insertLine`, `removeLine`, `selectLine`, `selectNewLine`, `commitLine`, `setSublistValue` | Required argument invalid, or the sublist is not editable |
| `SSS_MISSING_REQD_ARGUMENT` | any | A required option is missing or undefined |
| `INVALID_FLD_VALUE` | `setValue`, `setSublistValue`, `setCurrentSublistValue` | Value type does not match the field type |
| `A_SCRIPT_IS_ATTEMPTING_TO_EDIT_THE_1_SUBLIST_THIS_SUBLIST_IS_CURRENTLY_IN_READONLY_MODE_...` | `setCurrentSublistValue` | A read-only sublist field was edited. The full text has a longer suffix on Oracle's page |

## Choosing between modes

| Situation | Mode |
|---|---|
| Read-only access, reporting, small field reads | Standard (faster, per Oracle's FAQ) |
| Script supplies every value and the sourced values are not wanted | Standard |
| Values must follow NetSuite sourcing (customer terms, item rate, tax) | Dynamic |
| Editing `context.newRecord` in a User Event | Standard (no choice) |
| Subrecords on lines (inventory detail) | Either, with the matching method family |
