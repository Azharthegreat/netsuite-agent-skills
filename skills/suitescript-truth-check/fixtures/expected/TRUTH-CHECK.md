# SuiteScript Truth Check

- Catalog: NetSuite 2026.2, checked 2026-11-13 (catalog 1.0.1, rules 1.1.0, 55 modules, 24 with full member lists)
- Scanned: `fixtures/agent_written` (1 script file, 1 SDF script object file, 0 skipped)
- Result: **11 invalid**, 1 unverified (1 to look up, 0 warnings), 17 valid items. Exit code 2.

How to read the statuses: **invalid** means the catalog or a structural rule says the name is wrong here, so fix it. **unverified** means the catalog does not cover the name or a heuristic fired, so look it up and do not treat it as wrong. **valid** means the name matched the catalog. This is a static check and does not prove the script works in an account.

## Summary by file

| File | Type | API | Invalid | Unverified | Valid |
|---|---|---|---|---|---|
| `src/FileCabinet/SuiteScripts/ue_set_memo.js` | UserEventScript | 2.0 | 10 | 1 | 14 |
| `src/Objects/customscript_ue_set_memo.xml` | SDF object `<usereventscript>` | - | 1 | 0 | 3 |

## src/FileCabinet/SuiteScripts/ue_set_memo.js

Entry point script. Script type: UserEventScript. API version: 2.0. Module scope: SameAccount.

### Invalid: fix these

| Line | Rule | Name | Problem | Real name or fix |
|---|---|---|---|---|
| 8 | ST004 | `N/currentRecord` | N/currentRecord is a client-only module, and a UserEventScript runs on the server. The module is not available there. | Use the record from the entry point context, or N/record |
| 8, 10 | ST008 | `arrow function` | SuiteScript 2.1 syntax in a file annotated @NApiVersion 2.0. Server scripts on 2.0 are documented as ECMAScript 5.1. | Change the annotation to @NApiVersion 2.1. Rewriting in ES5.1 keeps the file on 2.0, which NetSuite plans to retire (verify the date in the current help) |
| 8 | ST009 | `3 dependencies, 2 parameters` | Fewer callback parameters than dependencies, and the code uses 'currentRecord', which is never bound to N/currentRecord. | Add the missing parameter in the same position as its dependency, or remove the dependency and the code that uses it |
| 10, 11, 16, 21 | ST008 | `const declaration` | SuiteScript 2.1 syntax in a file annotated @NApiVersion 2.0. Server scripts on 2.0 are documented as ECMAScript 5.1. | Change the annotation to @NApiVersion 2.1. Rewriting in ES5.1 keeps the file on 2.0, which NetSuite plans to retire (verify the date in the current help) |
| 12 | ST003 | `record.Type.SALESORDER` | N/record.Type has no value 'SALESORDER'. The catalog (NetSuite 2026.2) lists SALES_ORDER, which differs only by underscores or letter case. | `record.Type.SALES_ORDER` |
| 16 | ST002 | `record.loadRecord` | N/record has no member named 'loadRecord' in the catalog (NetSuite 2026.2). | `record.load` |
| 23 | ST003 | `search.Operator.EQUALS` | N/search.Operator has no value 'EQUALS' in the catalog (NetSuite 2026.2). | `search.Operator.EQUALTO` or `search.Operator.IS` |
| 28 | ST010 | `order.setFieldValue` | 'setFieldValue' is a SuiteScript 1.0 style name. A 2.x Record has no such member. Check the argument shape after renaming, because 2.x methods take an options object. | `order.setValue` |
| 35 | ST005 | `(none for UserEventScript)` | The returned object has no entry point that UserEventScript allows. Allowed: beforeLoad, beforeSubmit, afterSubmit. | - |
| 36 | ST005 | `beforeSave` | 'beforeSave' is not an entry point of UserEventScript. Allowed: beforeLoad, beforeSubmit, afterSubmit. | `beforeSubmit` |

### Unverified: look these up

| Line | Rule | Name | Problem | Closest catalog name |
|---|---|---|---|---|
| 27 | ST010 | `order.getSublistLineCount` | 'getSublistLineCount' is not in the catalog member list for record.Record. Look it up before keeping it. | `Record.getLineCount` or `Record.getSublistText` |

### Inventory

| Kind | Name | Lines | Status | Note |
|---|---|---|---|---|
| annotation | `@NApiVersion 2.0` | 4 | valid | - |
| annotation | `@NScriptType UserEventScript` | 5 | valid | - |
| annotation | `@NModuleScope SameAccount` | 6 | valid | - |
| define | `3 dependencies, 2 parameters` | 8 | invalid | ST009 |
| module | `N/currentRecord` | 8 | invalid | ST004. alias (no parameter), side client, complete |
| module | `N/record` | 8 | valid | alias record, side both, complete |
| module | `N/search` | 8 | valid | alias search, side both, complete |
| member | `record.load` | 11 | valid | N/record |
| member | `record.loadRecord` | 16 | invalid | ST002 |
| member | `search.create` | 21 | valid | N/search |
| enum | `record.Type.SALESORDER` | 12 | invalid | ST003 |
| enum | `record.Type.CUSTOMER` | 17 | valid | N/record |
| enum | `search.Type.CUSTOMER` | 22 | valid | N/search |
| enum | `search.Operator.EQUALS` | 23 | invalid | ST003 |
| object member | `context.newRecord.id` | 13 | valid | record.Record |
| object member | `order.getValue` | 18 | valid | record.Record |
| object member | `search.create().run` | 25 | valid | search.Search |
| object member | `search.create().run().getRange` | 25 | valid | search.ResultSet |
| object member | `order.getSublistLineCount` | 27 | unverified | ST010 |
| object member | `order.setFieldValue` | 28 | invalid | ST010 |
| object member | `order.save` | 29 | valid | record.Record |
| entry point | `(none for UserEventScript)` | 35 | invalid | ST005 |
| entry point | `beforeSave` | 36 | invalid | ST005 |
| syntax | `arrow function` | 8, 10 | invalid | ST008 |
| syntax | `const declaration` | 10, 11, 16, 21 | invalid | ST008 |

## src/Objects/customscript_ue_set_memo.xml

SDF script object, root element `<usereventscript>`.

### Invalid: fix these

| Line | Rule | Name | Problem | Real name or fix |
|---|---|---|---|---|
| 4 | ST012 | `scriptfile [/SuiteScripts/UE_Set_Memo.js]` | The path matches a file only when letter case is ignored. Write the path with the exact case of the file under FileCabinet. | `[/SuiteScripts/ue_set_memo.js]` |

### Inventory

| Kind | Name | Lines | Status | Note |
|---|---|---|---|---|
| sdf | `scriptid customscript_ue_set_memo` | 1 | valid | - |
| sdf | `scriptid customdeploy_ue_set_memo` | 6 | valid | - |
| sdf | `scriptfile [/SuiteScripts/UE_Set_Memo.js]` | 4 | invalid | ST012 |
| sdf | `object type usereventscript` | 1 | valid | @NScriptType UserEventScript |

## Limits

- Static text analysis only. It does not run the script or contact a NetSuite account.
- A clean result does not prove that the script deploys or behaves correctly.
- The catalog covers the modules listed in it for one release. Names outside it are unverified.
- Argument shapes, option names, field ids, record ids and search column names are not checked.
- Object methods are checked only on variables assigned directly from a cataloged factory call or from a context record property of a function parameter, and on parameters named newRecord or oldRecord. A variable that is also assigned from anything else is not judged.
- Aliases that are destructured, renamed, passed to helpers or accessed with brackets are not followed.
- ST008 detects a fixed list of 2.1 syntax features. Other ES2015 and later syntax, such as shorthand properties and destructured parameters, is not detected.
- Absolute module paths are resolved only against FileCabinet in the project. A file that lives only in the account (a bundle or SuiteApp) is listed as not resolved.
