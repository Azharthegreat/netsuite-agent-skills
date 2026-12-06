# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4387799721.html : SuiteScript 2.x User Event Script Type
- section_1512409310.html : How User Event Scripts are Executed (chaining rule, who can trigger them)
- section_4407992070.html : beforeSubmit (UserEventType values, xedit definition, Message record note)
- section_4407992281.html : afterSubmit (UserEventType values, async note)
- section_4407992596.html : context.UserEventType enum (values, VOID note, child custom record note)
- chapter_N3361453.html : User Event Script Best Practices
- chapter_N2998873.html : Setting Script Deployment Status (Testing vs Released)
- chapter_N2999041.html : Defining Script Audience
- chapter_N2997182.html : Setting Script Execution Event Type from the UI
- section_157496034201.html : Using the Context Filtering Subtab
- section_157960743044.html : Execution Contexts
- section_157960811083.html : Execution Context Types (CSV Import and SOAP preference notes)
- section_N355760.html and section_4676525683.html : CSV import preference "Run Server SuiteScript and Trigger Workflows"
- section_4170181850.html : Request-Level Preferences (SOAP runServerSuiteScriptAndTriggerWorkflows)
- section_4267283788.html : record.submitFields (does not state whether User Events fire)
- section_4375896105.html : Using the Script Execution Log Subtab
- section_N3352137.html : Governance on Script Logging (retention, 100,000 N/log calls per 60 minutes, log level raised automatically)
- section_4387798404.html : SuiteScript 2.x Client Script Type (edit mode only)
- section_1512507115.html : Client Script Reference (log.* ignored in form-attached client scripts)
- chapter_N3361924.html : Client Script Best Practices (Ctrl+Refresh when testing form-level scripts)
- chapter_N3170023.html : SuiteScript Supported Records

## Not verified

- Whether `record.submitFields` triggers User Events and with which type. Oracle's submitFields page is silent. The skill states this as likely, based on Oracle's definition of `xedit` and community reports, and says to confirm with the probe.
- Whether a workflow Custom Action save triggers User Events.
- The exact preference name and permission name that governs the SOAP request-level header. The skill avoids naming the permission.
- Preference names for REST web services scripting behaviour.
- Exact `runtime.ContextType` enum member names. The probe logs the real value of `runtime.executionContext` so you can read it in your own account.
- Oracle's pages differ on whether Testing runs for the owner only or for the owner and the audience. The skill tells the user to test as the owner.
