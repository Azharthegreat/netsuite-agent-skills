/**
 * @NApiVersion 2.1
 * @NScriptType ScheduledScript
 * @NModuleScope SameAccount
 *
 * Scheduled script that works through records in internal id order, stops before it runs out of
 * governance, and queues the next pass of itself. Checkpoint travels in a script parameter.
 * A custom record variant is described in references/checkpoint-patterns.md.
 *
 * Script parameters to create on the script record:
 *   custscript_example_last_id    Integer Number   last internal id fully processed (empty on the first pass)
 *   custscript_example_pass       Integer Number   pass number (empty on the first pass)
 *   custscript_example_next_dep   Free-Form Text   deployment id of the Not Scheduled continuation deployment
 *
 * Deployments (same script):
 *   customdeploy_example_start  Status Scheduled      starts pass 1
 *   customdeploy_example_next   Status Not Scheduled  receives continuations
 *
 * Replace the search in getBatch and the work in processRecord. Test in sandbox with BATCH_SIZE 5 and MAX_PASSES 3.
 * Do not tick Deployed in production without the user's approval.
 */
define(['N/runtime', 'N/search', 'N/task', 'N/log'], (runtime, search, task, log) => {

    const P_LAST_ID = 'custscript_example_last_id';
    const P_PASS = 'custscript_example_pass';
    const P_NEXT_DEP = 'custscript_example_next_dep';

    const BATCH_SIZE = 200;      // rows fetched per search call
    const MAX_PASSES = 20;       // hard stop so a bug cannot queue forever
    const RESERVE_UNITS = 150;   // 20 for submit(), plus room for the last record and logging

    const getBatch = (afterId) => {
        const s = search.create({
            type: 'customrecord_example',            // replace with your record type
            filters: [
                ['internalidnumber', search.Operator.GREATERTHAN, String(afterId)],
                'AND',
                ['isinactive', search.Operator.IS, 'F']
            ],
            columns: [search.createColumn({ name: 'internalid', sort: search.Sort.ASC })]
        });
        return s.run().getRange({ start: 0, end: BATCH_SIZE });
    };

    /** Must be safe to run twice on the same record: a restart reruns the instance from the top. */
    const processRecord = (id) => {
        // Do the work for one record here.
        log.debug('processed', String(id));
    };

    const requeue = (lastId, pass) => {
        const script = runtime.getCurrentScript();
        const nextDeployment = script.getParameter({ name: P_NEXT_DEP });
        if (!nextDeployment) {
            throw new Error('Script parameter ' + P_NEXT_DEP + ' is empty. Cannot queue the next pass.');
        }
        const params = {};
        params[P_LAST_ID] = lastId;
        params[P_PASS] = pass + 1;
        const t = task.create({
            taskType: task.TaskType.SCHEDULED_SCRIPT,
            scriptId: script.id,
            deploymentId: nextDeployment,
            params: params
        });
        // submit() costs 20 units. A script that resubmits itself gets no task id back at runtime,
        // and the new run waits until this execution ends.
        t.submit();
    };

    const execute = (context) => {
        const script = runtime.getCurrentScript();
        if (context.type === 'aborted') {
            log.audit('Restarted after an interruption', 'Running again from the passed checkpoint.');
        }

        let lastId = Number(script.getParameter({ name: P_LAST_ID })) || 0;
        const pass = Number(script.getParameter({ name: P_PASS })) || 1;
        let done = 0;
        let outOfBudget = false;

        while (!outOfBudget) {
            if (script.getRemainingUsage() < RESERVE_UNITS) { break; } // a search call also costs units
            const rows = getBatch(lastId);
            if (rows.length === 0) {
                log.audit('Complete', JSON.stringify({ pass: pass, lastId: lastId, doneThisPass: done }));
                return; // empty batch is the stop signal: no re-queue
            }
            for (let i = 0; i < rows.length; i++) {
                if (script.getRemainingUsage() < RESERVE_UNITS) {
                    outOfBudget = true;
                    break;
                }
                const id = Number(rows[i].id);
                processRecord(id);
                lastId = id;
                done += 1;
            }
        }

        // Work remains. Queue the next pass, unless the cap is reached.
        if (pass >= MAX_PASSES) {
            log.error('Pass cap reached with work left', JSON.stringify({ pass: pass, lastId: lastId }));
            return;
        }
        log.audit('Queuing next pass', JSON.stringify({
            pass: pass, lastId: lastId, doneThisPass: done, unitsLeft: script.getRemainingUsage()
        }));
        requeue(lastId, pass);
    };

    return { execute };
});
