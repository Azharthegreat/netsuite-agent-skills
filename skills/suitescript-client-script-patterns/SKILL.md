---
name: suitescript-client-script-patterns
description: Reviews and writes SuiteScript 2.1 Client Scripts and avoids the usual traps: fieldChanged loops from setValue, sourcing timing and postSourcing, sublistChanged re-entry, currentRecord versus record, N/https calls from the browser, and N/ui/dialog inside saveRecord. Use when a client script loops, freezes the form, overwrites sourced values, saves without waiting for a confirm, or when someone asks for a validateField, saveRecord or postSourcing example.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteScript Client Script Patterns

Most client script bugs are timing and re-entry bugs. Setting a field fires the field's change handler, sourcing finishes after your next line has run, a dialog returns a promise to code that needed a boolean. The script looks right and misbehaves in the browser only. This skill gives the safe pattern for each trap and a review checklist.

## When to use
- A client script freezes the form or fires `fieldChanged` over and over.
- A value set by the script is replaced a moment later by a sourced value.
- Lines added by script come out empty or half-filled.
- A confirm dialog in `saveRecord` does not stop the save.
- Someone asks for a `validateField`, `postSourcing`, `sublistChanged` or `saveRecord` example, or wants a client script reviewed.

## Workflow
1. **Identify the host.** Entry point (`@NScriptType ClientScript`) or custom module, form-level or record-level, and the record (transaction forms matter for `postSourcing`).
2. **Read every `setValue`, `setCurrentSublistValue`, `commitLine` and `selectLine`.** For each, answer: does it fire a change handler that sets something back, does it trigger sourcing, is it inside `sublistChanged` or `fieldChanged`?
3. **Apply the pitfalls below** and rewrite only the code that has the problem. Keep field ids and business logic as they are.
4. **List entry points and return values** (`references/entry-points.md`). `validate*` and `saveRecord` return a boolean. The rest return nothing.
5. **Check what runs where.** Client scripts run in the browser, in edit mode only. Anything that must also run for imports, integrations or scripts belongs in a User Event.
6. **Give a test plan** the user can run in a sandbox form: type in the field, add a line, change the item, press Save, with the browser console open.

## Pitfalls and fixes

**1. Loop from `setValue` in `fieldChanged`.** `setValue` fires the change event unless told otherwise.
```javascript
// loops if the total handler writes back to qty
rec.setValue({ fieldId: 'custbody_example_total', value: qty * price });
// fix: ignore the secondary event, and skip the write when nothing changes
if (Number(rec.getValue({ fieldId: 'custbody_example_total' })) !== qty * price) {
    rec.setValue({ fieldId: 'custbody_example_total', value: qty * price, ignoreFieldChange: true });
}
```
`ignoreFieldChange: true` suppresses the field change and its secondary event. Default is false. Do not use it when another field must react to the new value.

**2. Sourcing overwrites your value.** Setting a field that sources others is multi-threaded. Oracle says to synchronize with `postSourcing` or `forceSyncSourcing: true`.
```javascript
rec.selectNewLine({ sublistId: 'item' });
rec.setCurrentSublistValue({ sublistId: 'item', fieldId: 'item', value: 39, forceSyncSourcing: true });
rec.setCurrentSublistValue({ sublistId: 'item', fieldId: 'quantity', value: 1, forceSyncSourcing: true });
rec.commitLine({ sublistId: 'item' });
```
Use `postSourcing` to react after a sourced field is filled. It works on transaction forms only, runs after the related fields have been set, and does not fire for a field with no related fields.

**3. `sublistChanged` re-entry.** Editing the sublist from inside `sublistChanged` fires it again. Use a guard and `try/finally`.
```javascript
let busy = false;
const sublistChanged = (context) => {
    if (busy || context.sublistId !== 'item') return;
    busy = true;
    try { updateFooter(context.currentRecord); } finally { busy = false; }
};
```
Where possible write only to body fields from `sublistChanged`, with `ignoreFieldChange: true`.

**4. Nested line selection.** While editing a current line, a nested handler must not select a different line of the same sublist, or the parent's changes can be lost (Oracle). Read other lines with `getSublistValue` instead.

**5. `currentRecord` versus `record`.** In a client script, use `scriptContext.currentRecord` (or `currentRecord.get()` in a custom module) for the open record. It is always dynamic, so use `setCurrentSublistValue`, `selectLine` and `commitLine`. Loading the open record again with `record.load` edits a copy, not the page. Use `N/record` for a different record, and the `.promise` variants so the UI is not blocked. Governance cost still applies: transaction load 10 units, custom record 2, other 5.

**6. `N/https` from the browser.** HTTPS only; HTTP is not allowed. `SecureString` and `createSecretKey` are server-only, so keys cannot be hidden in a client script. Call your own Suitelet or RESTlet (`https.requestSuitelet.promise`) and keep secrets there. Use the `.promise` variants and handle rejection. Each request costs 10 units.
```javascript
https.requestSuitelet.promise({
    scriptId: 'customscript_example_lookup',
    deploymentId: 'customdeploy_example_lookup',
    urlParams: { customerId: String(customerId) }
}).then((response) => {
    const data = JSON.parse(response.body);
    rec.setValue({ fieldId: 'custbody_example_status', value: data.status, ignoreFieldChange: true });
}).catch((e) => console.log('Lookup failed: ' + e.name + ' ' + e.message));
```

**7. Dialog in `saveRecord`.** `dialog.alert`, `dialog.confirm` and `dialog.create` return a Promise and run in client scripts only. `saveRecord` needs a synchronous boolean, so a dialog there cannot decide the save. Ask earlier, store the answer in a field, and let `saveRecord` read it.
```javascript
const saveRecord = (context) => {
    const rec = context.currentRecord;
    if (needsApproval(rec) && rec.getValue({ fieldId: 'custbody_example_confirmed' }) !== true) {
        message.create({ type: message.Type.ERROR, title: 'Confirm first', message: 'Use the Confirm button before saving.' }).show();
        return false;
    }
    return true;
};
```
Do not rely on undocumented DOM tricks to resubmit the form. Oracle states SuiteScript does not support direct access to the NetSuite UI through the DOM.

**8. `fieldChanged` is not called for URL-set values.** If a value arrives through the page URL, handle it in `pageInit`.

**9. `validateField` return.** Return `true` to accept and `false` to reject. It does not work for list or box fields.

**10. Logging.** If the script is attached to a form, `log.*` calls are ignored. Use `console.log`.

## Rules
- Client scripts run only in edit mode, in the browser, for one user. They are not a place for rules that must hold for imports, integrations or scripts. Use a User Event for those.
- Do not use `fireSlavingSync`. SuiteScript 2.x documents `ignoreFieldChange` and `forceSyncSourcing`; no 2.x documentation was found for `fireSlavingSync`.
- Use `setValue` with raw types (Number, Date, boolean). Use `setText` only for formatted strings.
- Check a field exists before using it when Advanced Employee Permissions may hide it (`getFields().includes(...)` on a loaded record).
- Prefer record-level (global) client scripts over form-level scripts, as Oracle advises. Test form-level scripts with a hard refresh.
- Searches in a client script use the signed-in user's role, so a role that cannot see the record gets no results.
- Do not edit subrecords through `currentRecord`. It does not permit it.

## Output
1. The corrected script or the diff, with each fix labelled by the pitfall number.
2. A short list of risks left (for example, logic that should also run on import).
3. A manual test plan for a sandbox form.
4. Anything not verified, marked "verify in your account".

## Example
Request: "When the user changes Discount %, we recalc Net, which writes back Discount %, and the page freezes."

Answer shape: pitfall 1. The Net handler sets Discount % without `ignoreFieldChange`. Fix: compare before writing, add `ignoreFieldChange: true` to the write, keep one direction of calculation. Add a console check: the handler should log once per user change.
