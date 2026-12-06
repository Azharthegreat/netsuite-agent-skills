# Sources

Oracle NetSuite Help Center pages used (all under https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4480364878.html : Map/Reduce Governance (hard and soft limits, persisted data, key and value sizes)
- section_0801064715.html : Map/Reduce Script Best Practices (return a search object, restarts, Buffer Size)
- section_1522350075.html : Map/Reduce Terminology
- article_0901045042.html : Map/Reduce Key Concepts (stages, passing data between stages)
- bridgehead_4387802529.html : Map/Reduce Script Stages
- section_4685231336.html : Map/Reduce Script Entry Points and API (context and summary properties)
- section_4412447940.html : getInputData (return types, SuiteQL object reference, error behaviour)
- article_0901033444.html : Map/Reduce Script Code Samples (summarize error handling)
- section_1499299768.html : Map/Reduce Script Error Handling
- section_1517279521.html : retryCount and exitOnError
- section_1491509438.html : Execution of Restarted Map/Reduce Stages
- section_1509578980.html : Map/Reduce Script Deployment Record (field defaults and ranges)
- section_1518645558.html : Map/Reduce Yielding
- section_157185630390.html : Setting a Concurrency Limit on Your Map/Reduce Script Deployment in SDF
- section_157072844224.html : SuiteScript 2.1 API Governance (usage units per call)
- section_N3351480.html : Script Type Usage Unit Limits
- section_158316295024.html : Using SuiteQL with the N/query Module in SuiteScript (100,000 results across all pages when SuiteAnalytics Connect is not enabled)
- section_157960542026.html : query.runSuiteQL(options) (maximum 5,000 results; use runSuiteQLPaged)
- section_N3352137.html : Governance on Script Logging
- section_4296359529.html : N/runtime Module (getRemainingUsage, getParameter)
- chapter_N2999459.html : Creating Script Parameters
- chapter_N2999041.html : Defining Script Audience (no audience for map/reduce)

## Not verified

- Behaviour of `getRemainingUsage()` per invocation inside map/reduce: Oracle's N/runtime page has no map/reduce note.
- Whether the 5,000-result `runSuiteQL` limit or the 100,000-result SuiteQL cap applies to the `suiteql` object returned from `getInputData`.
- Error text for two parallel jobs saving the same record: not in the pages above.
- The response for a reduce invocation that exceeds its hard limit: Oracle's table leaves it blank.
