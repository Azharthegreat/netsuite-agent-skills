# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4460429314.html : SuiteScript 2.1 Workflow Action Script Type (purpose, Return Type on the Parameters subtab, workflow field, Store Result In, sample)
- section_1516394504.html : SuiteScript 2.1 Workflow Action Script Entry Points and API (onAction)
- section_4460429414.html : onAction(scriptContext) (newRecord, oldRecord, form, type, workflowId; save not allowed; void; since 2016.1)
- section_158378266601.html : Creating and Using Workflow Action Scripts (Applies To: All Records, error if another record type is added, script parameters, workflow definition parameters, runtime.executionContext WORKFLOW)
- section_N2807069.html : Storing a Return Value from a Custom Action Script in a Workflow Field (Return Type, same-type workflow field, Store Result In)
- section_N3351480.html : Script Type Usage Unit Limits (Workflow Action: 1,000 per workflow state, all actions combined)
- section_157072844224.html : SuiteScript 2.1 API Governance
- article_160098628783.html : Differences Between SuiteScript 1.0 and SuiteScript 2.x Script Types (1.0 to 2.x parameter mapping)
- section_4296359529.html : N/runtime Module (getParameter, executionContext)

Community only (used for one guard in the skill, not for any limit or API name):

- Oracle Community and NetSuite Professionals threads reporting `oldRecord` as null in some triggers.

## Not verified

- The list of Return Type options on the Parameters subtab. Not in the Oracle pages used. Read it on your script record.
- Whether a value set with `newRecord.setValue` is kept after the action, for each trigger type. Oracle's sample sets a value but does not state the rule.
- Which triggers give a null `oldRecord`. Reported by users, not documented by Oracle.
- Supported record types for a given Applies To setting.
- Where to read the workflow's own run history in your UI (workflow history on the record, workflow instances). Menu paths differ by release, check your account.
- What a user sees when `onAction` throws. Oracle's pages used do not describe it. Test with a deliberate error in sandbox.
