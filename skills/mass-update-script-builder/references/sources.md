# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4460452911.html : SuiteScript 2.1 Mass Update Script Type (on-demand only, Perform Update, no scheduling, no nesting, no status check, User Event triggers, audiences, Edit or Full permission, Applies To, sample)
- section_4557193103.html : SuiteScript 2.1 Mass Update Script Entry Points and API (each(params) is the only entry point)
- section_4460452985.html : each(params) (called once per record, params.id number, params.type string, void, since 2016.1)
- section_160192779772.html : Mass Update Scripts as XML Definitions (massupdatescript, scriptdeployment, recordtype, status TESTING or RELEASED)
- article_1103335211.html : Mass Updates (50-record start delay up to one minute, cannot stop or cancel, one mass update at a time, User Event scripts receive only the changed fields, Custom Updates)
- section_N667342.html : Defining a Mass Update (Criteria subtab, Preview, Apply column under 1,000 entries, Perform Update vs Save, Saved Mass Updates)
- section_N3351480.html : Script Type Usage Unit Limits (Mass Update: 1,000 usage units per record or execution of the script)
- section_157072844224.html : SuiteScript 2.1 API Governance (record.load, Record.save, record.submitFields, search.lookupFields, email.send, https costs)
- section_4296359529.html : N/runtime Module (getCurrentScript, getParameter, getRemainingUsage)
- chapter_N2999459.html : Creating Script Parameters

## Not verified

- Behaviour of the rest of a mass update run when `each` throws. Oracle's pages do not say. The template logs and continues by default, with a switch to rethrow. Test in sandbox.
- What the 1,000-unit limit means exactly. Oracle's table says "1,000 usage units per record or execution of the script". Read it as 1,000 for each `each` call, then confirm with `getRemainingUsage()` at the start and end of a test call.
- Which fields `record.submitFields` accepts on a given record type, and whether it sources dependent fields. Test the field you change.
- Whether a checkbox script parameter is returned as a boolean or as 'T' in a mass update. The template accepts both.
- A maximum number of records for one mass update. Oracle's pages state only the 50-record start behaviour and the 1,000-entry Apply column threshold.
- The exact menu label for the category under which a custom update appears. Oracle says expand each mass update category under Lists > Mass Update > Mass Updates and look under Custom Updates.
