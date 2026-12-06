# Entry points and annotation values

These are the sets `ss_check.py` uses for ST005 and ST006. They live in `scripts/rules.json` under
`script_types`, `api_versions` and `module_scopes`.

Verify note: the sets below were read from the SuiteScript script type pages and the JSDoc tags page
in the NetSuite Help Center on 2026-11-13 (NetSuite 2026.2). NetSuite adds script types and entry
points over time. Verify against current documentation before relying on this table for a newer
release, and update `rules.json` when it changes.

## Entry points per @NScriptType

| `@NScriptType` | Allowed entry points | Runs on | SDF object type |
|---|---|---|---|
| `ClientScript` | `pageInit`, `fieldChanged`, `postSourcing`, `sublistChanged`, `lineInit`, `validateField`, `validateLine`, `validateInsert`, `validateDelete`, `saveRecord`, `localizationContextEnter`, `localizationContextExit` | client | `clientscript` |
| `UserEventScript` | `beforeLoad`, `beforeSubmit`, `afterSubmit` | server | `usereventscript` |
| `Suitelet` | `onRequest` | server | `suitelet` |
| `Restlet` | `get`, `post`, `put`, `delete` | server | `restlet` |
| `ScheduledScript` | `execute` | server | `scheduledscript` |
| `MapReduceScript` | `getInputData`, `map`, `reduce`, `summarize` | server | `mapreducescript` |
| `MassUpdateScript` | `each` | server | `massupdatescript` |
| `Portlet` | `render` | server | `portlet` |
| `WorkflowActionScript` | `onAction` | server | `workflowactionscript` |
| `BundleInstallationScript` | `beforeInstall`, `afterInstall`, `beforeUpdate`, `afterUpdate`, `beforeUninstall` | server | `bundleinstallationscript` |
| `SDFInstallationScript` | `run` | server | `sdfinstallationscript` |
| `EventSubscriber` | `handle` | server | not checked |

Extra rules the tool applies:

- **Map/Reduce**: `getInputData` is required, and at least one of `map` and `reduce` must be present.
  A `config` key in the returned object is accepted (the map/reduce configuration options, verify
  in the map/reduce entry points topic).
- **Client scripts**: a returned key that is not an entry point is reported as unverified, not invalid,
  because a client script can export a function for a button. A near-exact miss (`pageinit`,
  `fieldChange`) is invalid. A hint-table name (`onLoad`, `onSave`, `onSubmit`, `onChange`) is invalid
  only when the returned object has no real entry point. When the object already has one, the key is
  unverified with the hint as the closest name: renaming a button handler called `onSave` to
  `saveRecord` would make it run on every save.
- **Other script types**: a key within the difflib cutoff of an allowed name is invalid. A key with no
  close match is unverified, because NetSuite does not call it.
- **One script type per file**: a key that is an entry point of a different script type
  (`onRequest` in a User Event) is invalid. Short generic names (`get`, `post`, `put`, `delete`, `each`,
  `map`, `reduce`, `render`, `execute`, `run`, `handle`) are not used for that test.
- The `delete` entry point of a RESTlet is often written as a quoted key (`'delete': doDelete`). The
  tool reads quoted keys.

### Script types known by name only

These values are accepted for `@NScriptType`, and their entry points are not checked:
`ConsolidatedRateAdjustorPlugin`, `CustomGLPlugin`, `CustomTool`, `EmailCapturePlugin`,
`PaymentGatewayPlugin`, `PluginTypeImpl`, `PromotionsPlugin`, `ShippingPartnersPlugin`,
`TaxCalculationPlugin`.

Any other value that ends in `Plugin` is reported as unverified. Other unknown values are invalid when
they are close to a known type (`UserEventScripts`) and unverified when they are not.

### Common wrong names and the real entry point

| Agent wrote | Script type | Real entry point |
|---|---|---|
| `beforeSave`, `onBeforeSubmit` | User Event | `beforeSubmit` |
| `afterSave`, `onAfterSubmit` | User Event | `afterSubmit` |
| `onBeforeLoad`, `beforeRecordLoad` | User Event | `beforeLoad` |
| `onLoad`, `onInit`, `onPageInit` | Client | `pageInit` (see the client script rule above) |
| `onSave`, `onSubmit` | Client | `saveRecord` (see the client script rule above) |
| `onChange`, `onFieldChange`, `fieldChange` | Client | `fieldChanged` (see the client script rule above) |
| `postSource` | Client | `postSourcing` |
| `handleRequest`, `request` | Suitelet | `onRequest` |
| `doGet`, `onGet`, `doPost`, `onPost` | RESTlet | `get`, `post` |
| `run`, `main` | Scheduled | `execute` |
| `getInput`, `summary`, `summarise` | Map/Reduce | `getInputData`, `summarize` |

A function can have any name inside the file. Only the key in the returned object must be the entry
point name: `return { beforeSubmit: setMemo };` is fine.

## Annotation values

| Tag | Accepted values | Required |
|---|---|---|
| `@NApiVersion` | `2.0`, `2.x`, `2.X`, `2.1` | Yes for entry point scripts. Optional for custom modules |
| `@NScriptType` | The types in the tables above | Yes for entry point scripts. Leave it out of custom modules |
| `@NModuleScope` | `SameAccount` (default), `TargetAccount`, `Public` | No |
| `@NAmdConfig` | A path to a JSON configuration file | No. The tool notes it and does not resolve it |

Notes:

- The tags belong in a JSDoc block comment (`/** ... */`). The tool reads block comments only and
  warns when it finds a tag in a `//` comment.
- `2.x` and `2.X` are the same value. Which version `2.x` runs as is decided in the account, so the
  tool reports 2.1 syntax under `2.x` as a warning, not as invalid.
- Prefer `2.1` for new scripts. The SuiteScript 2.1 JSDoc Tags page, read on 2026-11-13, says scripts
  that use SuiteScript 2.0 or 2.x are planned for removal in NetSuite 2028.2 and must be updated to
  2.1. Verify the date against the current help. The tool still accepts `2.0` and `2.x` and does not
  report them on their own.
- The tool accepts `@NScriptType` and `@NModuleScope` values that differ from the table only by letter
  case and records the catalog spelling in the inventory. The documentation does not state case rules,
  so prefer the spelling in the table.
- NetSuite validates these tags on upload and when a script record is created. The documented error
  codes include `INVALID_API_VERSION`, `MISSING_SCRIPT_TYPE`, `WRONG_SCRIPT_TYPE` and
  `SCRIPT_OF_API_VERSION_20_MUST_IMPLEMENT_A_SCRIPT_TYPE_INTERFACE`. See "Entry Point Script Validation"
  in the help for the current list.

## A correct header and return, per common type

```js
/**
 * @NApiVersion 2.1
 * @NScriptType UserEventScript
 * @NModuleScope SameAccount
 */
define(['N/record', 'N/log'], (record, log) => {
    const beforeSubmit = (context) => { /* ... */ };
    return { beforeSubmit };
});
```

```js
/**
 * @NApiVersion 2.1
 * @NScriptType MapReduceScript
 */
define(['N/search'], (search) => {
    const getInputData = () => search.load({ id: 'customsearch_example' });
    const map = (context) => { /* ... */ };
    const summarize = (summary) => { /* ... */ };
    return { getInputData, map, summarize };
});
```

```js
/**
 * @NApiVersion 2.1
 * @NScriptType Restlet
 */
define([], () => {
    const get = (params) => ({ ok: true });
    const remove = (params) => ({ deleted: params.id });
    return { get, 'delete': remove };
});
```

## Fixing an ST005 or ST006 finding

1. Decide what the script is meant to be. The deployment target tells you: a record event is a User
   Event, a page is a Suitelet, a form behaviour is a Client script.
2. If the annotation is right, rename the returned key to the allowed entry point.
3. If the returned keys are right, correct the annotation.
4. In an SDF project, check that the script object's root element matches the same type (ST012).
5. Rerun the check.
