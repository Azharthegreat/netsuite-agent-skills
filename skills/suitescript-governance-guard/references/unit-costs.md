# Unit costs

The estimate is only as good as this table. Every figure below ships in `scripts/costs.json`, was read from the NetSuite help topic **SuiteScript 2.1 API Governance** and was last checked on **2026-11-13**. NetSuite can change a cost in any release. Before you rely on a number for a production decision, open that help topic in your own account and compare.

Contents: record classes, record calls, search and query, other modules, modules that cost nothing, methods priced by receiver, governed calls the tool does not price, editing `costs.json`.

## Record classes

Record calls are priced by the kind of record, read from the `type` option of the call.

| Class | How the tool decides | Examples |
|---|---|---|
| transaction | The id is in the `transaction` list, or starts with `customtransaction`, `customsale` or `custompurchase` | `salesorder`, `invoice`, `itemfulfillment`, `journalentry`, `vendorbill` |
| custom | The id starts with `customrecord` | `customrecord_line_audit` |
| other | The id is in the `other` list | `customer`, `inventoryitem`, `employee`, `location`, `supportcase` |
| assumed | The type is a variable, an expression, or a literal missing from every list | `type: context.newRecord.type`, `type: recType` |

An assumed call is priced at the transaction rate, the highest, and the row is labelled ASSUMED. One assumed row is enough to turn PASS into WARN, because the true figure may be lower and the tool cannot tell.

What counts as a literal:

- A string: `type: 'salesorder'`.
- An enum member: `type: record.Type.SALES_ORDER`. The member name is lower-cased and the underscores removed, which gives the record id.
- A constant declared once in the same file and in scope: `const AUDIT = 'customrecord_audit'` then `type: AUDIT`, or `const TYPES = { AUDIT: 'customrecord_audit' }` then `type: TYPES.AUDIT`. A function parameter with the same name hides the constant, and the call is then assumed.

For `record.transform` the tool reads `fromType` to price the call and `toType` to price the later `save`.

The class lists are a starting set, not the full Records Browser. The custom transaction prefixes in particular should be verified against the ids in your account. If your script touches a type that is missing, add its id to `record_classes.transaction` or `record_classes.other` in `costs.json`.

## Record calls (N/record)

Units are shown as transaction / custom / other.

| Table key | Units | Verify against |
|---|---|---|
| `N/record.load` | 10 / 2 / 5 | API Governance, N/record |
| `N/record.create` | 10 / 2 / 5 | API Governance, N/record |
| `N/record.copy` | 10 / 2 / 5 | API Governance, N/record |
| `N/record.transform` | 10 / 2 / 5 | API Governance, N/record |
| `N/record.submitFields` | 10 / 2 / 5 | API Governance, N/record |
| `N/record.delete` | 20 / 4 / 10 | API Governance, N/record |
| `Record.save` | 20 / 4 / 10 | API Governance, N/record |
| `N/record.attach` | 10 | API Governance, N/record |
| `N/record.detach` | 10 | API Governance, N/record |

Reading and writing values on a loaded record (`getValue`, `setValue`, `getSublistValue`, `selectLine`, `commitLine` and the rest) costs nothing. The cost is in the load and the save.

Two consequences worth remembering:

- Load, change, save on a transaction is 30 units. `submitFields` on the same record is 10.
- Loading a record only to read fields costs 10, 2 or 5. `search.lookupFields` costs 1.

## Search and query (N/search, N/query)

| Table key | Units | Notes |
|---|---|---|
| `N/search.lookupFields` | 1 | |
| `N/search.load` | 5 | Loading a saved search |
| `N/search.delete` | 5 | |
| `N/search.global` | 10 | |
| `N/search.duplicates` | 10 | |
| `Search.save` | 5 | |
| `Search.runPaged` | 5 | |
| `PagedData.fetch` | 5 | Each page fetched |
| `ResultSet.each` | 10 | Each call to `each`, not each result |
| `ResultSet.getRange` | 10 | Each call to `getRange` |
| `N/query.runSuiteQL` | 10 | |
| `N/query.runSuiteQLPaged` | 10 | |
| `N/query.load` | 5 | |
| `N/query.delete` | 5 | |
| `Query.run` | 10 | |
| `Query.runPaged` | 10 | |

`search.create` and `Search.run` are listed in the help topic with no units. The cost of a search lands on the call that reads results: `each`, `getRange`, `runPaged` or `fetch`. The help topic also lists `Page.next` and `Page.prev` at 5 units; the tool does not track them.

How the paged calls are counted:

- `Search.runPaged` is charged once where it is written.
- `PagedData.fetch` inside a loop is charged once for each page, when the paged data was made outside that loop: pages = assumed rows / page size, rounded up. The page size is the `pageSize` literal (or a constant declared once) passed to `runPaged`. With no `pageSize` the documented default of 50 is used (`PagedData.defaultPageSize` in `limits.json`, verify against the N/search help). A page size the tool cannot read is taken as 50 and the row is marked ASSUMED.
- `ResultSet.getRange` inside a loop is charged once for each page in the same way, when the result set was made outside the loop and the range moves from pass to pass. The rows per call are read from `end: start + 1000`. When that cannot be read, 1,000 is used and the row is marked ASSUMED.
- A search made inside the loop is a search for every row. Its calls stay "per iteration".

## Other modules

| Table key | Units |
|---|---|
| `N/http.get`, `N/http.post`, `N/http.put`, `N/http.delete`, `N/http.request` | 10 each |
| `N/https.get`, `N/https.post`, `N/https.put`, `N/https.delete`, `N/https.request` | 10 each |
| `N/https.requestRestlet`, `N/https.requestSuiteTalkRest` | 10 each |
| `N/https/clientCertificate.get`, `N/https/clientCertificate.post`, `N/https/clientCertificate.put`, `N/https/clientCertificate.delete`, `N/https/clientCertificate.request` | 10 each |
| `N/email.send` | 20 |
| `N/email.sendBulk`, `N/email.sendCampaignEvent` | 10 each |
| `N/file.load` | 10 |
| `N/file.delete` | 20 |
| `File.save` | 20 |
| `N/config.load` | 10 |
| `N/currency.exchangeRate` | 10 |
| `N/workflow.initiate`, `N/workflow.trigger` | 20 each |
| `N/transaction.void` | 10 |
| `N/render.bom`, `N/render.packingSlip`, `N/render.pickingTicket`, `N/render.statement`, `N/render.transaction`, `N/render.xmlToPdf` | 10 each |
| `N/redirect.toSavedSearch`, `N/redirect.toSavedSearchResult` | 5 each |
| `N/recordContext.getContext` | 10 |
| `N/action.executeBulk` | 50 |
| `N/format/i18n.getCurrencyFormatter`, `N/format/i18n.getNumberFormatter` | 10 each |
| `N/llm.generateText`, `N/llm.generateTextStreamed`, `N/llm.evaluatePrompt`, `N/llm.evaluatePromptStreamed` | 100 each |
| `N/llm.embed`, `N/llm.reRank` | 50 each |
| `N/documentCapture.documentToText`, `N/documentCapture.documentToStructure` | 100 each |
| `N/dataset.load`, `N/dataset.list`, `N/dataset.listPaged`, `N/dataset.describe` | 10 each |
| `N/workbook.loadWorkbook`, `N/workbook.list` | 10 each |
| `N/suiteAppInfo.isBundleInstalled`, `N/suiteAppInfo.isSuiteAppInstalled` | 5 each |
| `N/suiteAppInfo.listBundlesContainingScripts`, `N/suiteAppInfo.listInstalledBundles`, `N/suiteAppInfo.listInstalledSuiteApps`, `N/suiteAppInfo.listSuiteAppsContainingScripts` | 10 each |
| `N/certificateControl.createCertificate`, `N/certificateControl.deleteCertificate`, `N/certificateControl.findCertificates`, `N/certificateControl.findUsages`, `N/certificateControl.loadCertificate` | 10 each |
| `N/piremoval.deleteTask` | 20 |
| `N/machineTranslation.translate` | 100 |
| `N/crypto/certificate.createSigner`, `N/crypto/certificate.createVerifier`, `N/crypto/certificate.signXml`, `N/crypto/certificate.verifyXmlSignature` | 10 each |
| `N/keyControl.createKey`, `N/keyControl.deleteKey`, `N/keyControl.findKeys`, `N/keyControl.loadKey` | 10 each |
| `N/auth.changeEmail`, `N/auth.changePassword` | 10 each |
| `N/translation.get`, `N/translation.load` | 1 each |
| `N/task/accounting/recognition.checkStatus` | 50 |
| `RecognitionTask.submit` | 20 |

The `.promise` form of a call costs the same as the plain form and is priced the same way. `RecognitionTask.submit` is the table key for `MergeArrangementsTask.submit` and `MergeElementsTask.submit`, priced when the task comes from `recognition.create` in a visible scope.

A request through N/http, N/https or N/https/clientCertificate inside a loop also raises GOV004.

## Modules that cost nothing

`costs.json` carries a `free_modules` list: the N/ modules whose module-level calls all show no units in the help topic, checked on the same date. A call into one of them counts as zero.

`N/cache`, `N/commerce/recordView`, `N/compress`, `N/crypto`, `N/crypto/random`, `N/currentRecord`, `N/datasetLink`, `N/encode`, `N/error`, `N/format`, `N/log`, `N/plugin`, `N/portlet`, `N/runtime`, `N/sftp`, `N/task`, `N/ui/dialog`, `N/ui/message`, `N/ui/serverWidget`, `N/url`, `N/util`, `N/xml`.

Three things follow from that list:

- A module that has at least one priced call under `calls` is also known. Its other calls count as zero, as the help topic lists them.
- A call into an N/ module that is in neither place is reported as **NOT IN TABLE, not counted** and the entry point is WARN. The tool does not guess. Look the call up in the help topic, then add it under `calls` or add the module to `free_modules`.
- Being on the free list covers module-level calls only. `N/cache`, `N/sftp` and `N/task` return objects whose methods are governed. See the next two sections.

### Task submit

`Task.submit` is priced by the `taskType` passed to `task.create`.

| task.TaskType member | Units |
|---|---|
| `SCHEDULED_SCRIPT`, `MAP_REDUCE`, `WORKFLOW_TRIGGER` | 20 |
| `RECORD_ACTION` | 50 |
| `CSV_IMPORT`, `ENTITY_DEDUPLICATION`, `SEARCH`, `QUERY`, `SUITE_QL` | 100 |

When the task type cannot be read from the code, the tool prices the submit at 100 and marks it ASSUMED.

## Methods priced by receiver

Some governed calls are methods on an object, so there is no module alias to read. The tool prices them from what the receiver is.

| Call in code | Priced as | When |
|---|---|---|
| `x.save()` | `Record.save` by class | `x` was assigned from `record.load`, `create`, `copy` or `transform` in a visible scope, or the call is chained onto one |
| `x.save()` | `File.save` | `x` came from `file.create` or `file.load` |
| `x.save()` | `Search.save` | `x` came from `search.create` or `search.load` |
| `x.save()` | `Record.save` at the transaction rate, ASSUMED | The tool cannot tell what `x` is |
| `x.each(...)`, `x.getRange(...)` | `ResultSet.each`, `ResultSet.getRange` | The receiver chain contains `.run(`, or `x` was assigned from such a chain |
| `x.fetch(...)` | `PagedData.fetch` | The receiver chain contains `.runPaged(` on a search, or `x` was assigned from one |
| `x.run()`, `x.runPaged()` | `Query.run`, `Query.runPaged` | `x` came from `query.create` or `query.load`, also through `toSuiteQL()` |
| `x.runPaged()` | `Search.runPaged` | `x` came from `search.create` or `search.load` |
| `x.runPaged()` | 10 units, the `Query.runPaged` rate, ASSUMED | The tool cannot tell what `x` is. Query, SuiteQL and Dataset `runPaged` cost 10, a search costs 5 |
| `x.run()` | `Query.run`, ASSUMED | The tool cannot tell what `x` is, and the result is read with `asMappedResults`, `results` or `iterator` |
| `x.submit()` | `Task.submit` | `x` came from `task.create` |
| `x.submit()` | `RecognitionTask.submit` | `x` came from `recognition.create` |

A parameter or local variable with the same name as a module alias hides the module inside its scope. In `(record) => { record.save(); }` the save is priced as `Record.save` at the transaction rate, ASSUMED. A call that is in the cost table for that module, such as `record.load`, is still priced there and marked ASSUMED, because the tool cannot tell which meaning applies.

## Governed calls the tool does not price

These appear in the help topic with a cost, but they are methods on objects the tool does not track, so they count as zero in the estimate and no warning is raised. If a script uses them, add the units by hand.

| Call | Units in the help topic (verify) |
|---|---|
| `Cache.get`, `Cache.put`, `Cache.remove` (N/cache) | 1 to 2 |
| `Connection.download`, `Connection.upload` (N/sftp) | 100 |
| `Connection.list`, `makeDirectory`, `move`, `removeDirectory`, `removeFile` (N/sftp) | 10 |
| `ServerResponse.renderPdf` | 10 |
| `MapReduceScriptTaskStatus` getters | 10 to 25 |
| `CurrencyFormatter.format`, `NumberFormatter.format` (N/format/i18n) | 10 |
| `Dataset.run` | 10 |
| `Workbook.runPivot` | 10 per intersection returned |
| `PiRemovalTask.run`, `PiRemovalTask.deleteTask` | 20 |
| `Page.next`, `Page.prev` (N/search) | 5 |
| `x.each()`, `x.getRange()`, `x.fetch()`, `x.submit()` when `x` is a parameter or comes from another file | 10, 10, 5, and 20 to 100 |

Three related cases are priced, but on an assumption, so the row is marked ASSUMED and the verdict is WARN:

- `save()` on an object the tool cannot identify is priced as `Record.save` at the transaction rate (20). That covers `Certificate.save`, `Key.save` and `Dataset.save` (10 in the help topic) and `PiRemovalTask.save` (20).
- `runPaged()` on an object the tool cannot identify is priced at 10. That covers `Dataset.runPaged` and `SuiteQL.runPaged`.
- `SuiteQL.run` and `SuiteQL.runPaged` reached through `query.create(...).toSuiteQL()` are priced at the `Query.run` and `Query.runPaged` rate, which is the same 10 units.

## Editing costs.json

Every entry has the same three required fields. The script refuses to run (exit code 3) if one is missing, and the integrity test fails.

```json
"N/search.lookupFields": {
  "units": 1,
  "source": "SuiteScript 2.1 API Governance help topic, N/search table",
  "checked": "2026-11-13"
}
```

- `units`: a whole number, or an object with `transaction`, `custom` and `other` when `"priced_by": "record_class"` is set.
- `source`: where the number came from, in words a colleague can follow.
- `checked`: the date you last compared it with the help topic, as `YYYY-MM-DD`.

To price a module-level call that is missing, add a key of the form `N/<module>.<method>` under `calls`. The module part must match the dependency string in `define([...])` exactly.

To tell the tool that a module has no governed module-level call, add its dependency string to `free_modules.modules` and update `free_modules.checked`. The section needs `modules`, `source` and `checked`, like every other entry.

To use your own table without touching the shipped one, copy the file and pass it:

```
python scripts/governance_guard.py src/ --costs my-costs.json
```

When you update a number after a NetSuite release, change `checked` on that entry and `table_checked` at the top, so the next reader knows how fresh the table is. The report header prints `table_checked`.
