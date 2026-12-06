# SuiteScript 1.0 names in 2.x code, and what to write instead

Agents trained on years of SuiteScript 1.0 samples mix its names into 2.x files. Two forms show up:

- **Global functions and objects** (`nlapiLoadRecord`, `nlobjSearchFilter`). Rule ST007.
- **1.0 method names on 2.x objects** (`rec.setFieldValue(...)`, `mySearch.runSearch()`). Rule ST010.

The mappings below follow the SuiteScript 1.0 to 2.x API map topics (functions and objects) in the
NetSuite help. The tables in `scripts/rules.json` (`nlapi_map`, `legacy_object_methods`) hold the same data for the
checker. A rename is never enough on its own: read "Signature differences" at the end.

## Record object: nlobjRecord methods to record.Record

These also apply to `currentRecord.CurrentRecord` in client scripts, except where noted.

| 1.0 method | 2.x member | Notes |
|---|---|---|
| `getFieldValue(name)`, `getFieldValues(name)` | `getValue({ fieldId })` | Multi-select returns an array |
| `setFieldValue(name, value)`, `setFieldValues` | `setValue({ fieldId, value })` | |
| `getFieldText(name)`, `getFieldTexts` | `getText({ fieldId })` | |
| `setFieldText(name, text)`, `setFieldTexts` | `setText({ fieldId, text })` | |
| `getLineItemCount(group)` | `getLineCount({ sublistId })` | |
| `getLineItemValue(group, name, line)` | `getSublistValue({ sublistId, fieldId, line })` | Line index starts at 0 |
| `setLineItemValue(group, name, line, value)` | `setSublistValue({ sublistId, fieldId, line, value })` | `Record` only. Standard mode |
| `getLineItemText(group, name, line)` | `getSublistText({ sublistId, fieldId, line })` | |
| `selectLineItem(group, line)` | `selectLine({ sublistId, line })` | Dynamic mode |
| `selectNewLineItem(group)` | `selectNewLine({ sublistId })` | Dynamic mode |
| `getCurrentLineItemValue(group, name)` | `getCurrentSublistValue({ sublistId, fieldId })` | Dynamic mode |
| `setCurrentLineItemValue(group, name, value)` | `setCurrentSublistValue({ sublistId, fieldId, value })` | Dynamic mode |
| `commitLineItem(group)` | `commitLine({ sublistId })` | Dynamic mode |
| `insertLineItem(group, line)` | `insertLine({ sublistId, line })` | |
| `removeLineItem(group, line)` | `removeLine({ sublistId, line })` | |
| `findLineItemValue(group, name, value)` | `findSublistLineWithValue({ sublistId, fieldId, value })` | Returns -1 when not found |
| `getAllFields()` | `getFields()` | `Record` only |
| `getAllLineItemFields(group)` | `getSublistFields({ sublistId })` | `Record` only |
| `getId()` | `id` | Property, no parentheses |
| `getRecordType()` | `type` | Property |
| `createSubrecord`, `editSubrecord`, `viewSubrecord` | `getSubrecord({ fieldId })` | Subrecord scripting differs in 2.x. Read the subrecord help topic |
| `getMatrixCount`, `getMatrixField`, `getMatrixValue` | `getMatrixHeaderCount`, `getMatrixHeaderField`, `getMatrixHeaderValue` | |
| `getLineItemMatrixValue`, `getLineItemMatrixField` | `getMatrixSublistValue`, `getMatrixSublistField` | |
| `submit()`, `submitRecord()` | `save()` | Not 1.0 methods. A common blend of `nlapiSubmitRecord` and 2.x |

## Global functions: nlapi to 2.x

| 1.0 function | 2.x call | Module |
|---|---|---|
| `nlapiLoadRecord(type, id)` | `record.load({ type, id })` | `N/record` |
| `nlapiCreateRecord(type)` | `record.create({ type })` | `N/record` |
| `nlapiCopyRecord(type, id)` | `record.copy({ type, id })` | `N/record` |
| `nlapiTransformRecord(type, id, toType)` | `record.transform({ fromType, fromId, toType })` | `N/record` |
| `nlapiDeleteRecord(type, id)` | `record.delete({ type, id })` | `N/record` |
| `nlapiSubmitRecord(rec)` | `rec.save()` | method on the record |
| `nlapiSubmitField(type, id, fields, values)` | `record.submitFields({ type, id, values: { field: value } })` | `N/record` |
| `nlapiAttachRecord`, `nlapiDetachRecord` | `record.attach(options)`, `record.detach(options)` | `N/record` |
| `nlapiGetNewRecord()`, `nlapiGetOldRecord()` | `context.newRecord`, `context.oldRecord` | entry point context |
| `nlapiGetFieldValue(name)` and the other current-record functions | methods on `context.currentRecord` or `currentRecord.get()` | `N/currentRecord` (client) |
| `nlapiGetRecordId()`, `nlapiGetRecordType()` | `rec.id`, `rec.type` | properties |
| `nlapiLookupField(type, id, fields)` | `search.lookupFields({ type, id, columns })` | `N/search` |
| `nlapiSearchRecord(type, id, filters, columns)` | `search.create({ type, filters, columns })` or `search.load({ id })`, then `.run()` | `N/search` |
| `nlapiCreateSearch`, `nlapiLoadSearch` | `search.create(options)`, `search.load(options)` | `N/search` |
| `new nlobjSearchFilter(name, join, operator, value)` | `search.createFilter({ name, join, operator, values })` | `N/search` |
| `new nlobjSearchColumn(name, join, summary)` | `search.createColumn({ name, join, summary })` | `N/search` |
| `nlapiSearchDuplicate`, `nlapiSearchGlobal` | `search.duplicates(options)`, `search.global(options)` | `N/search` |
| `nlapiLogExecution(type, title, details)` | `log.debug`, `log.audit`, `log.error`, `log.emergency` with `{ title, details }` | `N/log` |
| `nlapiGetContext()` | `runtime.getCurrentScript()`, `runtime.getCurrentUser()`, `runtime.getCurrentSession()` | `N/runtime` |
| `nlapiGetUser()`, `nlapiGetRole()`, `nlapiGetSubsidiary()` | `runtime.getCurrentUser()` then `.id`, `.role`, `.subsidiary` | `N/runtime` |
| `nlapiSendEmail(author, recipient, subject, body)` | `email.send({ author, recipients, subject, body })` | `N/email` |
| `nlapiRequestURL(url, postdata, headers)` | `https.get`, `https.post`, `https.request` (or `N/http` for plain HTTP) | `N/https` |
| `nlapiResolveURL(type, id, deploy)` | `url.resolveScript`, `url.resolveRecord`, `url.resolveTaskLink` | `N/url` |
| `nlapiSetRedirectURL(type, id)` | `redirect.toRecord`, `redirect.toSuitelet`, `redirect.toTaskLink`, `redirect.redirect` | `N/redirect` |
| `nlapiStringToDate(str)` | `format.parse({ value, type: format.Type.DATE })` | `N/format` |
| `nlapiDateToString(date)` | `format.format({ value, type: format.Type.DATE })` | `N/format` |
| `nlapiFormatCurrency(str)` | `format.format({ value, type: format.Type.CURRENCY })` | `N/format` |
| `nlapiLoadFile(id)`, `nlapiCreateFile`, `nlapiDeleteFile` | `file.load({ id })`, `file.create(options)`, `file.delete({ id })` | `N/file` |
| `nlapiSubmitFile(file)` | `fileObj.save()` | method on the file |
| `nlapiCreateForm(title)`, `nlapiCreateList`, `nlapiCreateAssistant` | `serverWidget.createForm({ title })`, `createList`, `createAssistant` | `N/ui/serverWidget` |
| `nlapiCreateError(code, details)` | `error.create({ name, message })` | `N/error` |
| `nlapiScheduleScript(scriptId, deployId, params)` | `task.create({ taskType: task.TaskType.SCHEDULED_SCRIPT, ... }).submit()` | `N/task` |
| `nlapiInitiateWorkflow`, `nlapiTriggerWorkflow` | `workflow.initiate(options)`, `workflow.trigger(options)` | `N/workflow` |
| `nlapiLoadConfiguration(type)` | `config.load({ type })` | `N/config` |
| `nlapiExchangeRate(from, to, date)` | `currency.exchangeRate({ source, target, date })` | `N/currency` |
| `nlapiXMLToPDF(xml)` | `render.xmlToPdf({ xmlString })` | `N/render` |
| `nlapiStringToXML`, `nlapiXMLToString`, `nlapiEscapeXML` | `xml.Parser.fromString`, `xml.Parser.toString`, `xml.escape` | `N/xml` |
| `nlapiVoidTransaction(type, id)` | `transaction.void({ type, id })` | `N/transaction` |
| `nlapiYieldScript()`, `nlapiSetRecoveryPoint()` | No 2.x equivalent. Use a Map/Reduce script | |

## Other objects

| 1.0 | 2.x |
|---|---|
| `nlobjSearch.runSearch()` | `Search.run()` |
| `nlobjSearch.saveSearch(title, id)` | `Search.save()` after setting `title` and `id` |
| `nlobjSearch.getFilters()`, `setFilters`, `addFilter` | `Search.filters` property |
| `nlobjSearch.getColumns()`, `setColumns`, `addColumn` | `Search.columns` property |
| `nlobjSearch.getFilterExpression()`, `setFilterExpression` | `Search.filterExpression` property |
| `nlobjSearchResultSet.forEachResult(callback)` | `ResultSet.each(callback)` |
| `nlobjSearchResultSet.getResults(start, end)` | `ResultSet.getRange({ start, end })` |
| `nlobjSearchResult.getValue(name, join, summary)` | `Result.getValue({ name, join, summary })` |
| `nlobjContext.getRemainingUsage()` | `runtime.getCurrentScript().getRemainingUsage()` |
| `nlobjContext.getSetting('SCRIPT', name)` | `runtime.getCurrentScript().getParameter({ name })` |
| `nlobjContext.getExecutionContext()` | `runtime.executionContext` |
| `nlobjContext.getUser()`, `getRole()`, `getEmail()`, `getName()` | `runtime.getCurrentUser()` then `.id`, `.role`, `.email`, `.name` |
| `nlobjContext.getDeploymentId()`, `getScriptId()` | `runtime.getCurrentScript()` then `.deploymentId`, `.id` |
| `nlobjFile.getValue()` | `File.getContents()` |
| `nlobjFile.getName()`, `getId()`, `getSize()`, `getType()`, `getURL()` | `File.name`, `.id`, `.size`, `.fileType`, `.url` |
| `nlobjForm.addSubList`, `addSubTab`, `getSubList` | `Form.addSublist`, `addSubtab`, `getSublist` (lower-case l and t) |
| `nlobjForm.setScript(id)` | `Form.clientScriptModulePath` or `Form.clientScriptFileId` |
| `nlobjForm.setTitle(title)` | `Form.title` |
| `nlobjRequest.getParameter(name)` | `context.request.parameters.name` |
| `nlobjRequest.getMethod()`, `getBody()` | `context.request.method`, `context.request.body` |
| `nlobjResponse.write(text)`, `writePage(form)` | `context.response.write({ output })`, `context.response.writePage(form)` |
| `nlobjError.getCode()`, `getDetails()` | `e.name`, `e.message` |

## Signature differences to watch after a rename

Renaming is the easy half. These differences cause the second failure, and the checker does not look
at arguments.

1. **Options object.** Almost every 2.x call takes one object with named properties.
   `rec.setFieldValue('memo', 'x')` becomes `rec.setValue({ fieldId: 'memo', value: 'x' })`. Passing
   positional arguments to a renamed method fails at run time.
2. **Sublist lines start at 0.** 1.0 line numbers start at 1. A loop `for (i = 1; i <= count; i++)`
   becomes `for (i = 0; i < count; i++)`. The API map in the help states this difference.
3. **Sublist and field names.** 1.0 "group" or "type" is `sublistId`. 1.0 "name" or "fldnam" is
   `fieldId` on records and `name` on search columns and filters.
4. **Value types.** In 2.x `getValue` returns typed values where 1.0 returned strings: a checkbox is
   `true` or `false` (1.0 used `'T'` and `'F'`), a date field is a `Date` object, a multi-select is
   an array. Comparisons such as `=== 'T'` need to change. Verify the type for the field you read.
5. **Search filter operators.** 1.0 used lower-case strings (`'anyof'`, `'is'`). 2.x accepts
   `search.Operator` values such as `search.Operator.ANYOF`. There is no `EQUALS`: use `EQUALTO` for
   numbers and `IS` for text. In `createFilter` the property is `values`, plural.
6. **Search results.** `nlapiSearchRecord` returned an array or `null`. In 2.x you run the search and
   read results with `each`, `getRange` or `runPaged`. Each has its own result limits: verify them in
   the `N/search` help before relying on a count.
7. **lookupFields.** `search.lookupFields` returns an object. Select fields come back as an array of
   objects with `value` and `text`, where `nlapiLookupField` returned the id. Verify against a real
   result.
8. **Saving.** `nlapiSubmitRecord(rec, doSourcing, ignoreMandatory)` becomes
   `rec.save({ enableSourcing, ignoreMandatoryFields })`. `nlapiSubmitField` takes parallel arrays,
   `record.submitFields` takes a `values` object.
9. **Dynamic and standard mode.** `record.load` and `record.create` return a standard mode record
   unless you pass `isDynamic: true`. `selectLine`, `selectNewLine`, `commitLine` and the
   `setCurrentSublist...` methods need dynamic mode. In standard mode use `setSublistValue` with a
   line index. Rule ST011 warns about the common case.
10. **Context objects.** 1.0 entry point functions received positional arguments (`type`, `form`,
    `request`). 2.x entry points receive one context object (`context.type`, `context.form`,
    `context.newRecord`, `context.request`).
11. **Modules must be loaded.** Every 2.x call needs its module in the `define` list, in the same
    position as its parameter (rule ST009).
12. **Logging.** `nlapiLogExecution('DEBUG', title, details)` becomes
    `log.debug({ title: title, details: details })`. The level is the method name.

## A worked conversion

```js
// 1.0
function beforeSubmit(type) {
    var rec = nlapiGetNewRecord();
    var count = rec.getLineItemCount('item');
    for (var i = 1; i <= count; i++) {
        if (rec.getLineItemValue('item', 'custcol_hold', i) === 'T') {
            rec.setFieldValue('memo', 'On hold');
        }
    }
    nlapiLogExecution('DEBUG', 'lines', count);
}
```

```js
// 2.1
/**
 * @NApiVersion 2.1
 * @NScriptType UserEventScript
 */
define(['N/log'], (log) => {
    const beforeSubmit = (context) => {
        const rec = context.newRecord;
        const count = rec.getLineCount({ sublistId: 'item' });
        for (let i = 0; i < count; i++) {
            if (rec.getSublistValue({ sublistId: 'item', fieldId: 'custcol_hold', line: i }) === true) {
                rec.setValue({ fieldId: 'memo', value: 'On hold' });
            }
        }
        log.debug({ title: 'lines', details: count });
    };
    return { beforeSubmit };
});
```
