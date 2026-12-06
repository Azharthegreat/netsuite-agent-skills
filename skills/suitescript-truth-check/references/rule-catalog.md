# Rule catalog: ST001 to ST013

Each rule lists what it looks at, the status it gives, one example and the fix. "Complete" and
"partial" refer to the `complete` flag in `scripts/catalog.json` (see `catalog-format.md`).

## Statuses and severities

| Status | Severity in JSON | Meaning | Action |
|---|---|---|---|
| invalid | `error` | The catalog or a structural rule says the name does not exist or is not allowed here | Fix it |
| unverified | `lookup` | The catalog does not cover the name | Look it up in the official help |
| unverified | `warning` | A heuristic rule fired and needs a human or account-level check | Check by hand |
| valid | (inventory only) | The name matched the catalog | Nothing |

Exit code: 2 if any finding is invalid, else 1 if any is unverified or a file could not be checked,
else 0. Exit code 3 is an input error.

Suggestions come from two places. A small hint table in `rules.json` covers names that agents invent
often (for example `loadRecord`, `beforeSave`, `EQUALS`). When a hint exists it is the only suggestion.
Everything else comes from `difflib.get_close_matches` with a cutoff of 0.6. A name that differs from
a real one only by case or underscores (`SALESORDER`, `MAPREDUCE`) is matched exactly.

---

## ST001: unknown N/ module

A dependency path that starts with `N/` and is not in the catalog.

- Close match in the catalog: **invalid**, with the closest module.
- No close match: **unverified**. The module may be new or may be invented. Look it up.
- A path in a family the catalog does not list (`N/commerce/...`): **unverified**.
- A module the catalog marks as no longer supported (`N/sso`): **unverified**, warning.

```js
define(['N/records', 'N/ui/serverwidget'], function (record, ui) {   // both invalid
```

Fix: `N/record`, `N/ui/serverWidget`. Module paths are case sensitive in the tool because the catalog
spelling is the documented one. Members of an unknown module are not checked until the path is fixed.

## ST002: member not on the module

`alias.member` where `alias` is a define parameter bound to a cataloged module and `member` is not in
that module's methods, properties, objects or enums.

- Complete module: **invalid**, with the closest member.
- Partial module: **unverified**.
- Module known by name only: one **unverified** finding for the whole module.
- `alias.method.promise` when the catalog lists no promise variant: **unverified**.

```js
var rec = record.loadRecord({ type: 'customer', id: 7 });   // invalid, closest: record.load
log.info({ title: 'x' });                                    // invalid, closest: log.audit
task.schedule({});                                           // unverified, N/task is partial
```

Fix: use the suggested member, then check its options in the help. `record.lookupFields` is a common
blend: the real call is `search.lookupFields` in `N/search`.

Compiled TypeScript and Babel output reach a default import as `alias.default.member`
(`record_1.default.load(...)`). The tool reads that as `alias.member`, so the member, enum and object
checks still run. The `default` step is never reported and never gets a suggestion. A namespace import
(`record = __importStar(record)`) compiles to plain `record.load(...)` and is checked as usual.

## ST003: enum or enum value not in the catalog

`alias.Enum.VALUE` where the enum is unknown, or the value is not in the enum's list.

- Complete value list: **invalid**, with the closest value.
- Partial list (`record.Type`, `search.Type`, `format.Type`, `file.Type`, `config.Type`,
  `runtime.ContextType`, `https.Method`): **unverified**, with the closest value.
- Partial list, and the value equals a listed value once underscores and letter case are ignored
  (`SALESORDER` against `SALES_ORDER`): **invalid**, with that value. The match is exact, so this is
  not a guess about a value the list might be missing.
- Enum known by name only (for example `format.Timezone`): one **unverified** finding per enum.

```js
operator: search.Operator.EQUALS      // invalid: use EQUALTO (numbers) or IS (text)
type: record.Type.SALESORDER          // invalid: the listed value is record.Type.SALES_ORDER
type: record.Type.SALES_ORDERS        // unverified: closest is record.Type.SALES_ORDER
type: serverWidget.FieldType.TXT      // invalid: closest is serverWidget.FieldType.TEXT
```

Fix: use the listed value. For an unverified value, open the enum's help page. If the value is real,
add it to the catalog.

## ST004: module on the wrong side

The script type runs on one side and the module is documented for the other. Side comes from the
modules table in the help: `client`, `server`, `both`, or `verify` when the documentation and practice
do not agree. `verify` never produces a finding.

```js
/** @NScriptType UserEventScript */
define(['N/currentRecord'], function (currentRecord) {    // invalid: client-only module
```

Fix:

- `N/currentRecord` in a server script: use `context.newRecord` from the entry point, or `N/record`.
- `N/ui/dialog` in a server script: show the dialog from a client script.
- A server module (`N/file`, `N/task`, `N/render`, `N/ui/serverWidget` and others) in a client script:
  move the work to a Suitelet or RESTlet and call it from the client script.

Custom modules without `@NScriptType` are not side checked, because the tool cannot know who loads them.

## ST005: entry points

The keys of the object the module returns are compared with the entry points allowed for the script
type (`entry-points.md`). The tool reads a returned object literal, a returned variable that is built
in the callback (`var exports = {}; exports.pageInit = ...; return exports;`), an arrow callback that
returns an object, and the AMD `exports` object that compiled TypeScript uses.

- Key close to an allowed name, or in the hint table: **invalid**, with the allowed name. A hint-table
  key gets the hint as its only suggestion (`beforeSave` gives `beforeSubmit`).
- Key that is an entry point of another script type: **invalid**.
- No allowed key at all, or no return: **invalid**.
- Map/Reduce without `getInputData`, or with neither `map` nor `reduce`: **invalid**.
- Key with no close match: **unverified**.
- Client scripts often export a function for a custom button, which is legitimate. So for a client
  script:
  - a near-exact miss (`pageinit`, `fieldChange`) is **invalid**;
  - a hint-table name (`onSave`, `onSubmit`, `onChange`, `onLoad`) is **invalid** only when the
    returned object has no real entry point at all. When it has one, the key is **unverified** with
    the hint as the closest name, because it may be a button handler;
  - any other key is **unverified**.
- Returned value the tool cannot read (a function call, a spread): **unverified**.

```js
/** @NScriptType UserEventScript */
return { beforeSave: beforeSave };                 // invalid: beforeSubmit

/** @NScriptType ClientScript */
return { pageInit: pageInit, onSave: onSave };     // onSave unverified: closest is saveRecord
return { onLoad: onLoad, onSave: onSave };         // both invalid: no real entry point is returned
```

Fix: rename the key, or correct `@NScriptType` if the script really is another type. Do not rename an
unverified client script key without asking: `onSave` runs when a button calls it, `saveRecord` runs on
every save.

## ST006: annotations

- `@NApiVersion` not one of `2.0`, `2.x`, `2.X`, `2.1`: **invalid**.
- `@NScriptType` present and `@NApiVersion` missing: **invalid**.
- `@NScriptType` close to a known type (`UserEventScripts`, `RestletScript`): **invalid**. The suggestion
  comes from the `script_type_aliases` table, then a unique name-contains match, then a strict spelling
  match, never a weak guess. Entry points are then checked against the suggested type. A type the rules do not
  know and that ends in `Plugin`, or has no close match: **unverified**.
- A misspelled tag (`@NScriptTyp`, `@NApiversion`): **invalid**.
- No `@NScriptType` while the returned object has distinctive entry point names, or while an SDF
  script object points at the file: **invalid**.
- `@NModuleScope` not one of `SameAccount`, `TargetAccount`, `Public`: **invalid**.
- A tag written in a `//` comment: **unverified**, warning. Put the tags in a `/** ... */` block.

A file with a `define` call and no `@NScriptType` is treated as a custom module. That is normal for a
library and produces no finding.

## ST007: SuiteScript 1.0 names in a 2.x file

Any identifier that starts with `nlapi` or `nlobj` followed by a capital letter, outside comments and
strings. Always **invalid**: 1.0 APIs cannot be called from 2.x scripts.

```js
nlapiLogExecution('DEBUG', 'title', 'details');    // invalid: log.debug(options)
var rec = nlapiLoadRecord('customer', 7);          // invalid: record.load(options)
```

Fix: use the 2.x call from `one-to-two-names.md` and add the module to the define list. A file that has
no `define` or `require` call and no 2.x annotation is treated as SuiteScript 1.0 and skipped.

## ST008: language level

Under `@NApiVersion 2.0` the tool flags arrow functions, `let`, `const`, template literals, classes,
`async` and `await`, spread or rest syntax, optional chaining, nullish coalescing, `for...of` loops,
default parameter values, destructuring in a `var` declaration and the `**` operator.

Only the listed features are detected. Other ES2015 and later syntax is not: shorthand properties
(`{ a, b }`), destructured parameters, generators, getters written with newer forms, and so on. A file
with no ST008 finding is not proven to be ES5.1.

- `2.0` in a server script or a custom module: **invalid**.
- `2.0` in a client script: **unverified**, warning. The browser runs client scripts, so the syntax may
  work, but it is outside what 2.0 documents.
- `2.x`: **unverified**, warning. Which version `2.x` runs as is an account setting.
- `2.1`: nothing.

Fix: change the annotation to `@NApiVersion 2.1`. Rewriting in ES5.1 (`function`, `var`, string
concatenation) also clears the finding, but it keeps the file on 2.0. The SuiteScript 2.1 JSDoc Tags
page, read on 2026-11-13, says scripts that use SuiteScript 2.0 or 2.x are planned for removal in
NetSuite 2028.2 and must be updated to 2.1. Verify that date against the current help before you
plan around it. Do not change the annotation of a file that is already attached to a script record
without checking, because NetSuite restricts changing the API version of a file in use (verify in the
entry point script validation documentation).

## ST009: define dependencies and parameters

- More parameters than dependencies: **invalid**. The extra parameters are `undefined`.
- Fewer parameters, and the code uses the conventional name of an unbound dependency
  (`currentRecord.get()` with no `currentRecord` parameter): **invalid**.
- Fewer parameters, and the unbound dependency is `N/log` or `N/util`: **unverified**, warning, even
  when the code calls `log.debug(...)` or `util.isArray(...)`. The help topic "SuiteScript 2.x Global
  Objects" (read on 2026-11-13, verify against current documentation) lists `log` and `util` as
  global objects that are available without loading a module, so the call runs. The same topic
  recommends importing the modules explicitly, so add the parameter. The two modules are listed in
  `rules.json` under `global_modules`.
- Fewer parameters, nothing used: **unverified**, warning. The dependency is loaded and never bound.
- No dependency array, and the callback takes `require`, `exports`, `module` or a leading part of
  that list (`define(function (require) { var record = require('N/record'); ... })`): no finding.
  This is the AMD simplified wrapper. The NetSuite define Object page does not describe it, so the
  tool lists it in the inventory and does not judge it. Modules loaded with `require('N/...')` inside
  the callback are still checked.
- Order mismatch: a parameter is named like a different dependency in the same list
  (`['N/record', 'N/log', 'N/search']` with `(record, search, log)`): **invalid**. Members of the
  misplaced aliases are not checked until the order is fixed.

Fix: make the parameter list match the dependency array, position by position.

## ST010: object methods on tracked variables

Deliberately narrow. A variable is tracked when it is assigned directly from:

- a cataloged factory call: `record.load`, `record.create`, `record.copy`, `record.transform`,
  `search.create`, `search.load`, `currentRecord.get`, `runtime.getCurrentScript`,
  `runtime.getCurrentUser`, `runtime.getCurrentSession`, `file.load`, `file.create`, `file.copy`,
  `cache.getCache`, `render.create`, `serverWidget.createForm`, `config.load`, the `N/http` and
  `N/https` request methods;
- a method on a tracked variable whose return type is cataloged (`mySearch.run()`,
  `mySearch.runPaged()`);
- a property named `newRecord`, `oldRecord` or `currentRecord` read from a function parameter that
  is never reassigned (`context.newRecord`, `scriptContext.currentRecord`), including inside a
  nested callback;
- `await` on the promise form of a factory.

Two more cases are tracked without an assignment:

- a name destructured from a function parameter under one of those three property names
  (`const { newRecord, oldRecord: before } = context;` or `function beforeSubmit({ newRecord })`);
- a function parameter that is itself named `newRecord` or `oldRecord`
  (`function stamp(newRecord) { ... }`). This is a naming convention, not proof. The names are in
  `rules.json` under `context_record_parameter_names`.

Chains written directly on those are checked too (`record.load({...}).getFieldValue('x')`). A variable
that is ever assigned from something else is dropped, whatever it is called. These are not judged:

```js
const newRecord = JSON.parse(body);            // assigned from something else
newRecord.getId();
const payload = { newRecord: { submit: go } };
payload.newRecord.submit();                    // payload is not a function parameter
```

- Name in the 1.0 table for that object: **invalid**, with the 2.x name.
- Any other unknown name: **unverified**, with the closest member.

```js
var rec = record.load({ type: 'salesorder', id: 12 });
rec.setFieldValue('memo', 'x');          // invalid: rec.setValue
rec.getLineItemCount('item');            // invalid: rec.getLineCount
rec.getSublistLineCount('item');         // unverified: closest is Record.getLineCount
var other = helper.getRecord();
other.setFieldValue('memo', 'x');        // not judged: 'other' is not tracked
```

Fix: rename, then rewrite the arguments as an options object (see `one-to-two-names.md`).

## ST011: dynamic mode methods on a standard mode record

`selectLine`, `selectNewLine`, `commitLine`, `setCurrentSublistValue`, `setCurrentSublistText` or
`setCurrentMatrixSublistValue` called on a record that was loaded or created in the same function with
an options object that has no `isDynamic: true`. **unverified**, warning, one finding per variable.

```js
var so = record.create({ type: record.Type.SALES_ORDER });      // standard mode
so.selectNewLine({ sublistId: 'item' });                         // warning
```

Fix: add `isDynamic: true`, or use `setSublistValue` and `insertLine` with a line index. The rule does
not fire when the options are a variable or `isDynamic` is not a literal.

## ST012: SDF script objects

Runs only when the scanned path contains a folder with both `Objects` and `FileCabinet`. For each XML
file under `Objects` whose root element is a script object type:

- `scriptfile` matches a file only when case is ignored: **invalid**, with the exact path.
- `scriptfile` points at no file, or not at a `.js` file: **invalid**.
- `scriptfile` not wrapped in square brackets: **unverified**, warning.
- Root element does not match the file's `@NScriptType`, or a 2.x file has none: **invalid**.
- The referenced file is SuiteScript 1.0 (no `define` or `require` call and no 2.x annotation):
  **valid**, noted as "SuiteScript 1.0 file, type not checked". 1.0 files carry no JSDoc tags.
- The object names 1.0 entry functions (`<beforeloadfunction>`, `<defaultfunction>` and similar) and
  the file is a 2.x module without `@NScriptType`: **unverified**, warning.
- An XML file under `Objects` that is not well-formed: **invalid**, on the line the parser reports.
  This applies to every XML file there, not only script objects.
- An XML file with a DOCTYPE or ENTITY declaration: not parsed, **unverified**, warning.
- `scriptid` without the `customscript` prefix, deployment `scriptid` without `customdeploy`, or an id
  longer than the limit in `rules.json`: **invalid**.
- Characters other than lowercase letters, digits and underscores in an id: **unverified**, warning.
- XML file name different from the `scriptid`: **invalid**.

Details and fixes: `sdf-reference-rules.md`.

## ST013: custom module paths

A dependency that starts with `./` or `../` is resolved from the script's folder, with and without
`.js`. A dependency that starts with `/` is resolved from `FileCabinet` when the tool can find it.

Relative paths (`./lib/helper`):

- File exists only with different letter case: **invalid**, with the real path.
- No file: **invalid**.

Absolute paths (`/SuiteScripts/lib/helper`). The file can exist in the account without being in the
project, so a missing file is never invalid:

- File exists under `FileCabinet` only with different letter case: **invalid**, with the real path.
- Not found, and the top folder exists under `FileCabinet` in the project: **unverified**. Confirm
  the path in the account.
- Top folder is `SuiteBundles`, `SuiteApps` or `.bundle`, or the top folder is not in the project:
  no finding. The inventory lists the path as "not resolved". These files are installed in the
  account. The folder names are in `rules.json` under `sdf.account_folders`.
- A case-only match inside `SuiteBundles`, `SuiteApps` or `.bundle`: **unverified**.

Bare names (`lodash`, `SuiteScripts/lib/x`) and anything that depends on `@NAmdConfig`: not judged.

---

## findings.json fields

Top level: `tool`, `tool_version`, `catalog` (`release`, `checked_date`, `catalog_version`,
`rules_version`, `modules`, `complete_modules`), `scanned_path`, `sdf_project`, `summary`, `files`,
`skipped`, `limits`.

`summary`: `script_files`, `sdf_object_files`, `skipped_files`, `unchecked_files` (a subset of
`skipped_files`), `invalid`, `unverified`, `warnings` (a subset of `unverified`), `valid_items`,
`exit_code`.

Each entry in `skipped`: `path`, `reason`, `unchecked`. `unchecked` is `false` for a file outside the
tool's scope (SuiteScript 1.0, minified, too large, empty) and `true` for a file that should have been
checked and was not (not UTF-8, unreadable, an internal error). Any `unchecked` file makes the exit
code at least 1.

Each entry in `files`: `path`, `file_type` (`script` or `sdf object`), `api_version`, `script_type`,
`module_scope`, `role`, `inventory`, `findings`.

Each finding: `file`, `rule`, `status`, `severity`, `kind`, `name`, `line` (first line), `lines` (every
line), `message`, `suggestion` (a real name, or null), `advice` (free text, or null).

Each inventory item: `kind`, `name`, `lines`, `status`, `detail`, and `rules` when a rule fired on it.
