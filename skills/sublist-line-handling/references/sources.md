# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4273157892.html : Record.getLineCount(options) (both modes, no governance)
- section_4273157398.html : Record.findSublistLineWithValue(options) (first match, -1 if none, `value` optional, both modes)
- section_4273158210.html : Record.insertLine(options) (later lines move, count increases, SSS_INVALID_SUBLIST_OPERATION)
- section_4273165479.html : Record.removeLine(options) (ignoreRecalc, lineInstanceId, both modes)
- section_4273166777.html : Record.setSublistValue(options) (standard mode, line validation warning)
- section_4273169163.html : Record.selectLine(options) (dynamic mode)
- section_4273171484.html : Record.setCurrentSublistValue(options) (dynamic mode)
- section_4273168899.html : Record.commitLine(options) (dynamic mode)
- section_4273170152.html : Record.selectNewLine(options) (dynamic mode)
- section_4637584890.html : Record.getSublistSubrecord(options) (standard mode, line indexing from 0)
- section_4296712585.html : Record.removeSublistSubrecord(options) (standard mode)
- section_4296712054.html : Record.removeCurrentSublistSubrecord(options) (dynamic mode)
- section_4675625458.html : About Subrecords
- section_4675625582.html : Scripting Subrecords that Occur on Sublist Lines
- section_4675630276.html : Using SuiteScript 2.x to Edit a Subrecord that Occurs in a Sublist Field (method pairs per mode)
- section_4687606595.html : Creating an Inventory Detail Sublist Subrecord Example (standard and dynamic code, receiptinventorynumber vs issueinventorynumber, Advanced Bin / Numbered Inventory Management)
- section_4267258486.html : record.load(options) (10,000 line maximum)
- section_N3744760.html : Inventory Detail (web services; InventoryAssignmentList holds issueInventoryNumber and receiptInventoryNumber, receipt sample passes lot text)
- https://www.netsuite.com/help/helpcenter/en_US/srbrowser/Browser2021_2/script/record/inventorydetail.html : SuiteScript Records Browser, Inventory Detail. Its search index entry lists `issueinventorynumber` as type select (Serial/Lot Number). The page refused automated fetches, so read it in a browser.
- section_157072844224.html : SuiteScript 2.1 API Governance

## Not verified

- `lineuniquekey`. No Oracle help page for it was found. Community threads say it appears in searches and records, can change, and may not match the item sublist line id. The skill does not rely on it. Check in your account, in the Records Browser and by saving and reloading.
- The `line` (line id) field on transaction item sublists as a stable key. Not documented on the pages used.
- Field ids for line state on sales orders (quantity fulfilled, quantity billed, closed flag). Read them from the Records Browser for your record type.
- The description of `lineInstanceId` on `removeLine` is a single sentence on Oracle's page ("Use this parameter to specify where to remove the line"). Its exact use is not shown. The skill uses `line`.
- Behaviour of `ignoreRecalc: true` on a batch of removals and the effect on totals. Test in sandbox.
- That removing a line moves later lines up by one. The `insertLine` page states the matching behaviour for inserts (later lines move down). For `removeLine` it follows from the index model and was not stated on the removal page. Confirm with a sandbox record.
- Errors raised when assigned inventory quantity does not match the line quantity. Not looked up.
- Whether `setSublistValue` on `issueinventorynumber` accepts only the inventory number internal id, and whether `setSublistText` with the lot text works instead. Oracle's examples set only `receiptinventorynumber`. The select type comes from the Records Browser search entry.
- Whether `getSublistValue` returns the same type for numeric ids in every sublist. The helper compares strings for this reason.
- The helper code was not run in an account.
