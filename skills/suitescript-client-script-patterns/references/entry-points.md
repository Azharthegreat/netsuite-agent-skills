# Client script entry points

From Oracle's SuiteScript 2.x Client Script Type and Entry Points pages. `scriptContext.currentRecord` is a `CurrentRecord` in every entry point. Return values are given where the page states them.

| Entry point | Fires when | Return | Notes |
|---|---|---|---|
| `pageInit(scriptContext)` | Page finishes loading or form is reset | none | Runs on Edit, not on view. Use it for values passed in the page URL |
| `fieldChanged(scriptContext)` | A user or client changes a field. A `beforeLoad` User Event can also trigger it | `void` | Not run for field values set through the page URL. Context has `sublistId`, `fieldId`, `line`, `column` |
| `postSourcing(scriptContext)` | After a field that sources other fields has finished setting them | `void` | Transaction forms only. Waits for related field changes. Not triggered by a field with no related fields |
| `sublistChanged(scriptContext)` | After a sublist line is added, removed or edited | none | Guard against re-entry |
| `lineInit(scriptContext)` | A line is set up, such as selecting a line or adding a new one | none | |
| `validateField(scriptContext)` | A user or client changes a field | boolean: `true` accepts, `false` rejects | Works on fields added by `beforeLoad` User Events. Does not work for list or box fields |
| `validateLine(scriptContext)` | Before a line is added to an inline editor sublist | boolean | |
| `validateInsert(scriptContext)` | Before a new line is added to an edit sublist | boolean | |
| `validateDelete(scriptContext)` | Before a line is deleted from an edit sublist | boolean | |
| `saveRecord(scriptContext)` | After Submit is clicked, before the form is sent | boolean: `false` blocks the save | Must be synchronous. Oracle's sample returns false on a validation failure |
| `localizationContextEnter` / `localizationContextExit` | Record enters or leaves the localization context set on the deployment | none | Also set the localization context on the deployment's Context Filtering subtab |

The boolean returns for `validateLine`, `validateInsert` and `validateDelete` follow the same accept or reject convention as `validateField`. Oracle's table page does not repeat it, so confirm against the individual entry point topic before relying on it.

## `setValue` and `setCurrentSublistValue` options

| Option | Default | Effect |
|---|---|---|
| `ignoreFieldChange` | false | When true, the field change and its secondary event are ignored. Since 2015.2 |
| `forceSyncSourcing` | false | When true, dependent field values for empty fields are sourced synchronously. Fixes a browser timing issue where APIs run before sourcing completes. Since 2019.1. Also accepted by `setText`, `setValue`, `setCurrentSublistText`, `setMatrixHeaderValue`, `setCurrentMatrixSublistValue` |

`setCurrentSublistValue` works in dynamic mode only and has no governance cost. In standard mode use `setSublistValue`.

## Dynamic mode

`N/currentRecord` is always dynamic. It does not allow editing subrecords. It is read-only in view mode, so set methods fail there.

## `N/ui/dialog`

`dialog.alert`, `dialog.confirm`, `dialog.create` return a Promise and work in client scripts only. The dialog is modal, but the call does not pause your function; the answer arrives in `.then`.

## `N/https` in client scripts

Allowed in client and server scripts, HTTPS only. Client and server: `get`, `post`, `put`, `delete`, `request` and their `.promise` variants, `requestSuitelet` and `.promise`, `requestRestlet.promise`. Server only: `requestRestlet` (synchronous), `requestSuiteTalkRest`, `createSecureString`, `createSecretKey`. TLS 1.2 is required and the endpoint must chain to a trusted CA. Each request costs 10 units.
