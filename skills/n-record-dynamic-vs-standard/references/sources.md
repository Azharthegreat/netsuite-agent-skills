# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_1524156901.html : SuiteScript 2.1 Standard and Dynamic Record Modes (defaults, field order example, isDynamic, User Event newRecord, SSS_INVALID_API_USAGE and getText rules)
- section_4267258059.html : record.create(options) (isDynamic, defaultValues, 10/2/5 units)
- section_4267258486.html : record.load(options) (isDynamic, 10,000 line maximum)
- section_4267258260.html : record.copy(options)
- section_4267286323.html : Record.save(options) (enableSourcing standard only, ignoreMandatoryFields, 20/4/10 units)
- section_4273155868.html : Record.setValue(options) (value types, ignoreFieldChange, errors)
- section_4273166777.html : Record.setSublistValue(options) (standard mode only, line validation warning)
- section_4273167591.html : Record.setSublistText(options) (standard mode only)
- section_4273170152.html : Record.selectNewLine(options) (dynamic only)
- section_4273169163.html : Record.selectLine(options) (dynamic only)
- section_4273171484.html : Record.setCurrentSublistValue(options) (dynamic only, ignoreFieldChange, forceSyncSourcing, errors)
- section_4273168899.html : Record.commitLine(options) (dynamic only)
- section_4273158210.html : Record.insertLine(options) (both modes, later lines move down)
- section_4273165479.html : Record.removeLine(options) (both modes)
- section_4273157892.html : Record.getLineCount(options)
- section_4273157398.html : Record.findSublistLineWithValue(options)
- section_157072844224.html : SuiteScript 2.1 API Governance
- chapter_N3917921.html : SuiteScript FAQ (standard faster for read-only, dynamic for dependent writes)
- article_0111031555.html : Perform Field Sourcing Synchronously (forceSyncSourcing)
- section_4675630276.html : Using SuiteScript 2.x to Edit a Subrecord that Occurs in a Sublist Field (method pairs per mode)

## Not verified

- Field order requirements beyond Oracle's invoice example (`entity` before `terms`). Other dependent fields: check the UI in your account.
- Whether `defaultValues` is accepted for every field. Community threads report errors for some fields (a contact's names, for example). Test per record type.
- Which sublist fields are read-only on a given record type. The read-only error name on Oracle's page ends in a longer suffix that was truncated in the fetched text.
- Whether `insertLine` followed by `setCurrentSublistValue` and `commitLine` is the right pattern for every sublist. It follows Oracle's `insertLine` example (an attendee sublist). Test on the sublist you use.
- `CurrentRecord` behaviour in client scripts. Check `isDynamic` on the object rather than assuming.
- The `isDynamic` property on `record.transform`. Oracle's modes page says it follows the same default as create, copy and load. The transform method page was not fetched.
- The `A_SCRIPT_IS_ATTEMPTING...READONLY_MODE` error full name. Read it from the Execution Log.
- `getSublistValue` working in both modes. The method page was not fetched. It is used by every Oracle sublist example.
- article_0111031555.html (forceSyncSourcing) was seen in search results and not fetched in full.
