/**
 * @NApiVersion 2.1
 * @NScriptType UserEventScript
 * @NModuleScope SameAccount
 *
 * Probe: logs when each User Event entry point runs, which event type it received and
 * which execution context triggered it. It changes nothing on the record.
 *
 * Use: deploy as an extra deployment on the same record type in SANDBOX, with
 * Status Released, Log Level Audit, an Audience that includes the failing role,
 * Event Type blank, and Context Filtering with every context ticked.
 * Repeat the failing save, then read the Execution Log. Remove the deployment afterwards.
 * Deploying is a write to the account: ask the user first.
 */
define(['N/runtime', 'N/log'], (runtime, log) => {

    const describe = (entryPoint, context) => {
        const script = runtime.getCurrentScript();
        const user = runtime.getCurrentUser();
        let fieldIds = '';
        try {
            // For xedit this shows only the edited fields.
            fieldIds = context.newRecord ? context.newRecord.getFields().length + ' fields visible' : '';
        } catch (ignore) {
            fieldIds = 'fields not readable';
        }
        log.audit('UE PROBE ' + entryPoint, JSON.stringify({
            eventType: context.type,
            executionContext: runtime.executionContext,
            recordType: context.newRecord ? context.newRecord.type : null,
            recordId: context.newRecord ? context.newRecord.id : null,
            userId: user.id,
            roleId: user.role,
            deployment: script.deploymentId,
            visible: fieldIds
        }));
    };

    const beforeLoad = (context) => describe('beforeLoad', context);
    const beforeSubmit = (context) => describe('beforeSubmit', context);
    const afterSubmit = (context) => describe('afterSubmit', context);

    return { beforeLoad, beforeSubmit, afterSubmit };
});
