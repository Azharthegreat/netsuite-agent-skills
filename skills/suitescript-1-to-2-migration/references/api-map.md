# nlapi and nlobj to SuiteScript 2.1 module map

Built from Oracle's "SuiteScript 1.0 to SuiteScript 2.x API Map" pages (functions and objects), and the "APIs Not Directly Mapped" page. Parameters in 2.1 are always one options object. Confirm any row you depend on against the Oracle map before a production release. The map has rows marked "see notes", and Oracle states there is not always a 1:1 mapping.

## Record

| 1.0 | 2.1 | Module |
|---|---|---|
| nlapiLoadRecord | record.load(options) | N/record |
| nlapiCreateRecord | record.create(options) | N/record |
| nlapiCopyRecord | record.copy(options) | N/record |
| nlapiTransformRecord | record.transform(options) | N/record |
| nlapiSubmitRecord | Record.save(options) | N/record |
| nlapiSubmitField | record.submitFields(options) | N/record |
| nlapiDeleteRecord | record.delete(options) | N/record |
| nlapiAttachRecord, nlapiDetachRecord | record.attach(options), record.detach(options) | N/record |
| nlapiGetRecordId, nlapiGetRecordType | Record.id, Record.type (CurrentRecord.id, CurrentRecord.type in client scripts) | N/record, N/currentRecord |
| nlapiGetNewRecord | context.newRecord | User Event entry points |
| nlapiGetOldRecord | context.oldRecord (beforeSubmit and afterSubmit only) | User Event entry points |
| nlapiSubmitConfiguration, nlapiLoadConfiguration | Record.save(options), config.load(options) | N/record, N/config |
| nlapiCreateSubrecord, nlapiViewSubrecord, nlapiEditSubrecord | Record.getSubrecord(options) | N/record |
| nlapiRemoveSubrecord | Record.removeSubrecord(options) | N/record |
| nlapiVoidTransaction | transaction.void(options) | N/transaction |

## Fields and sublists (nlobjRecord methods and the matching nlapi functions)

| 1.0 | 2.1 |
|---|---|
| getFieldValue, getFieldValues | Record.getValue(options) |
| getFieldText, getFieldTexts | Record.getText(options) |
| setFieldValue, setFieldValues | Record.setValue(options) |
| setFieldText, setFieldTexts | Record.setText(options) |
| getField | Record.getField(options) |
| getAllFields | Record.getFields() |
| getLineItemCount | Record.getLineCount(options) |
| getLineItemValue | Record.getSublistValue(options) |
| getLineItemText | Record.getSublistText(options) |
| setLineItemValue | Record.setSublistValue(options) (standard mode) |
| getCurrentLineItemValue | Record.getCurrentSublistValue(options) |
| setCurrentLineItemValue | Record.setCurrentSublistValue(options) (dynamic mode) |
| selectLineItem | Record.selectLine(options) |
| selectNewLineItem | Record.selectNewLine(options) |
| commitLineItem | Record.commitLine(options) |
| insertLineItem | Record.insertLine(options) |
| removeLineItem | Record.removeLine(options) |
| findLineItemValue | Record.findSublistLineWithValue(options) |
| getLineItemField | Record.getSublistField(options) |
| getAllLineItemFields | Record.getSublistFields(options) |
| getId | Record.id |
| getRecordType | Record.type |
| get or set matrix values | Record.getMatrixHeaderValue, setMatrixHeaderValue and related Matrix methods |
| any DateTime value function | no direct equivalent, use N/format (format.Timezone, format.format, format.parse) |

## Search

| 1.0 | 2.1 | Module |
|---|---|---|
| nlapiSearchRecord | search.create(options) then Search.run(), or search.load(options) | N/search |
| nlapiCreateSearch | search.create(options) | N/search |
| nlapiLoadSearch | search.load(options) | N/search |
| nlapiLookupField | search.lookupFields(options) | N/search |
| nlapiSearchDuplicate | search.duplicates(options) | N/search |
| nlapiSearchGlobal | search.global(options) | N/search |
| nlobjSearchFilter, nlobjSearchColumn | search.Filter, search.Column | N/search |
| nlobjSearchResult, nlobjSearchResultSet | search.Result, search.ResultSet | N/search |
| nlobjSearch.runSearch | Search.run() | N/search |
| nlobjSearch.saveSearch | Search.save() | N/search |
| nlobjSearch.addFilter or setFilters | Search.filters (property) | N/search |
| nlobjSearch.addColumn or setColumns | Search.columns (property) | N/search |

## Runtime, context and user

| 1.0 | 2.1 | Module |
|---|---|---|
| nlapiGetContext | runtime.getCurrentScript(), runtime.getCurrentSession(), runtime.getCurrentUser() | N/runtime |
| nlobjContext.getRemainingUsage | Script.getRemainingUsage() | N/runtime |
| nlobjContext.getSetting('SCRIPT', name) | Script.getParameter(options) | N/runtime |
| nlobjContext.getFeature | runtime.isFeatureInEffect(options) | N/runtime |
| nlobjContext.getExecutionContext | runtime.executionContext | N/runtime |
| nlobjContext.getEnvironment | runtime.envType | N/runtime |
| nlobjContext.getCompany | runtime.accountId | N/runtime |
| nlobjContext.getPermission | User.getPermission(options) | N/runtime |
| nlobjContext.getSessionObject, setSessionObject | Session.get(options), Session.set(options) | N/runtime |
| nlapiGetUser, nlapiGetRole, nlapiGetDepartment, nlapiGetLocation, nlapiGetSubsidiary | runtime.getCurrentUser() and its id, role, department, location, subsidiary properties | N/runtime |
| nlapiLogExecution | log.debug, log.audit, log.error, log.emergency (options) | N/log |

## Other modules

| 1.0 | 2.1 | Module |
|---|---|---|
| nlapiSendEmail | email.send(options), email.sendBulk(options) | N/email |
| nlapiSendCampaignEmail | email.sendCampaignEvent(options) | N/email |
| nlapiSendFax | no equivalent | none |
| nlapiCreateEmailMerger | render.mergeEmail(options) | N/render |
| nlapiCreateFile, nlapiLoadFile | file.create(options), file.load(options) | N/file |
| nlapiSubmitFile | File.save() | N/file |
| nlapiDeleteFile | file.delete(options) | N/file |
| nlapiResolveURL | url.resolveRecord, url.resolveScript, url.resolveTaskLink | N/url |
| nlapiSetRedirectURL | redirect.redirect, redirect.toRecord, redirect.toSuitelet, redirect.toTaskLink | N/redirect |
| nlapiDateToString, nlapiStringToDate | format.format(options), format.parse(options) | N/format |
| nlapiFormatCurrency | format.format(options) | N/format |
| nlapiExchangeRate | currency.exchangeRate(options) | N/currency |
| nlapiAddDays, nlapiAddMonths | no equivalent, use JavaScript Date | none |
| nlapiScheduleScript | task.create(options) with `taskType: task.TaskType.SCHEDULED_SCRIPT`, then submit | N/task |
| nlapiGetJobManager, nlapiCreateCSVImport | task.create(options) | N/task |
| nlapiYieldScript, nlapiSetRecoveryPoint | no equivalent, Map/Reduce yields automatically | none |
| nlapiRequestURL | http.get, post, put, delete, request (options) | N/http |
| nlapiRequestURLWithCredentials | https.request(options), server scripts only | N/https |
| nlapiCreateError | error.create(options) | N/error |
| nlobjError.getCode, getDetails, getStackTrace | SuiteScriptError.name, .message, .stack | N/error |
| nlapiInitiateWorkflow, nlapiTriggerWorkflow | workflow.initiate(options), workflow.trigger(options) | N/workflow |
| nlapiEncrypt | N/crypto for hashing and HMAC, N/encode for encoding | N/crypto, N/encode |
| nlapiEscapeXML, nlapiStringToXML, nlapiXMLToString, nlapiSelectNode, nlapiValidateXML | xml.escape, Parser.fromString, Parser.toString, XPath.select, xml.validate | N/xml |
| nlapiXMLToPDF, nlapiPrintRecord, nlapiCreateTemplateRenderer | render.xmlToPdf, render.transaction and related render methods, render.create | N/render |
| nlapiCreateForm, nlapiCreateList, nlapiCreateAssistant | serverWidget.createForm, createList, createAssistant | N/ui/serverWidget |
| nlobjForm, nlobjSubList, nlobjField methods | serverWidget.Form, serverWidget.Sublist, serverWidget.Field | N/ui/serverWidget |
| nlobjRequest, nlobjResponse | http.ServerRequest, http.ServerResponse (Suitelet context.request, context.response) | N/http |
| nlobjFile getters and setters | File properties (name, folder, size, fileType, url, description, isOnline, isInactive) and File.getContents() | N/file |

## No direct equivalent (Oracle's list)

`nlapiAddDays`, `nlapiAddMonths` (use Date), `nlapiEncrypt` (N/crypto and N/encode), all DateTime get and set functions (N/format), `nlapiSetRecoveryPoint` (not needed), `nlapiYieldScript` (no alternative given), `nlobjCredentialBuilder.replace`, `nlobjPortlet.setRefreshInterval`, `nlobjResponse.setContentType` and `setEncoding` (use HTTP headers), `nlobjSublist.setLineItemValues` (set values one by one), `nlobjSubrecord.cancel` and `commit` (subrecords work differently).

## Not verified

Rows for form, render, task and XML objects were summarised from a longer Oracle page. Method names inside those families (for example the exact `render` methods) should be read on the Oracle map before use.
