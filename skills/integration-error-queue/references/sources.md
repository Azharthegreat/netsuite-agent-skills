# Sources

Oracle NetSuite Help Center (docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- Map/Reduce Governance (per entry point limits: getInputData 10,000 units, map 1,000 units and 5
  minutes, reduce 5,000 units, summarize 10,000 units; 200 MB persisted data; key 3,000
  characters, value 10 MB; Yield After Minutes 3 to 60): `section_4480364878.html`
- SuiteScript 2.x Map/Reduce Script Entry Points and API (summarize context, inputSummary.error,
  mapSummary.errors, isRestarted, executionNo, errors from previous attempts): `section_4685231336.html`
- SuiteScript 2.x Map/Reduce Script Type (yielding, parallelism chosen at deployment): `section_4387799161.html`
- Enabling Saved Search Scheduled Email (Send Emails According to Schedule, Schedule subtab,
  Send if No Results, inactive searches send nothing, one scheduled search per user at a time):
  `section_N681274.html`
- Displaying Saved Search Results on Your Dashboard (Custom Search portlet): `section_N689267.html`
- Custom Record Types as XML Definitions (customrecordtype sample): `section_1526908548.html`
- Custom Record Type Object Custom Fields: `section_1530728133.html`
- customrecordtype element reference: `SDFxml_372451363.html`
- customrecordcustomfield element reference (fieldtype, allowquickadd and the other child elements):
  `SDFxml_2670115109.html`
- generic_customfield_fieldtype values (CLOBTEXT, TEXTAREA, DATETIMETZ, INTEGER, SELECT, TEXT):
  `SDFxml_2791641793.html`
- Field Type Descriptions for Custom Fields (Free-Form Text 300 characters, Text Area 4,000 bytes,
  Long Text 1,000,000 in the UI and 100,000 with SuiteScript): `section_N2842731.html`

## Not verified, phrased accordingly in the skill

- The full element set of `customlist` objects. Import a UI-built list with
  `suitecloud object:import` and compare.
- Whether search result columns truncate Long Text, and at what length. The skill avoids the
  question by reading the payload with `record.load`.
- How a coarse `onorbefore today` filter treats a Date/Time field. The processor re-checks the
  exact time in `map`.
- The shortest repeat interval a Map/Reduce deployment or a scheduled saved search offers.
- The current number of Custom Search portlets allowed on the Home dashboard (Oracle's pages
  disagree on related limits).
- The internal ids of the custom list values after deployment.
