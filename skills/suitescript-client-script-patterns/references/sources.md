# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4387798404.html : SuiteScript 2.x Client Script Type (edit mode only, entry point list)
- section_4489981198.html : Client Script Entry Points and API (summary table)
- section_4410692508.html : fieldChanged(scriptContext)
- section_4410692646.html : postSourcing(scriptContext)
- section_4410693152.html : validateField(scriptContext)
- section_1512507115.html : Client Script Reference (log.* ignored when attached to a form, searches use the user's role)
- section_1512507152.html : Using the currentRecord Module in Client Scripts (saveRecord sample returning false)
- section_4625600928.html : N/currentRecord Module (always dynamic, subrecords, currentRecord versus record)
- chapter_N3361924.html : Client Script Best Practices (multi-threaded setValue, postSourcing or forceSyncSourcing, nested line selection, setValue versus setText, Ctrl+Refresh)
- article_0110045008.html : Perform Field Sourcing Synchronously (forceSyncSourcing)
- section_4273171484.html : Record.setCurrentSublistValue (ignoreFieldChange, forceSyncSourcing, dynamic mode only)
- section_4497725142.html : N/ui/dialog Module (Promise return, client scripts only, no DOM access)
- section_4418229131.html : N/https Module (client and server support, SecureString server only, TLS 1.2)
- section_157072844224.html : SuiteScript 2.1 API Governance (record and https unit costs)
- section_1512507271.html : Interfacing with Remote Objects in Client Scripts

## Not verified or not found

- `fireSlavingSync`: no SuiteScript 2.x documentation found. The skill tells the reader to use `ignoreFieldChange` and `forceSyncSourcing` instead.
- Return values of `validateLine`, `validateInsert`, `validateDelete`, `lineInit` and `sublistChanged`: Oracle's summary page lists them without return types. The skill follows the same accept or reject convention as `validateField` for the `validate*` ones and marks it as to be confirmed.
- That `commitLine` inside `sublistChanged` triggers `sublistChanged` again: standard behaviour, but Oracle's pages used here do not state it. The guard is cheap, so the skill recommends it anyway.
- `ClientResponse.body` in client scripts: Oracle's N/https table lists `body`, `code` and `headers` as server scripts although client calls return the object. The skill says to confirm in the account.
- Any official way to resubmit the form after an asynchronous dialog: none found. Community answers rely on undocumented DOM internals and are not recommended.
