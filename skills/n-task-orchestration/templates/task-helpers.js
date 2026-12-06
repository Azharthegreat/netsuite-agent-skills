/**
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 *
 * Custom module (no @NScriptType): helpers around N/task for server scripts.
 * Load with define(['./example_task_helpers'], (tasks) => { ... }). Adjust the path.
 *
 * Submitting a task that writes data in production needs the user's approval. Test in sandbox.
 * Script and deployment ids below are placeholders.
 */
define(['N/task', 'N/log'], (task, log) => {

    const DONE = [task.TaskStatus.COMPLETE, task.TaskStatus.FAILED];

    /**
     * Submits a Map/Reduce deployment. Omit deploymentId to let NetSuite pick an idle deployment.
     * Returns { ok, taskId, reason }. ok is false when the task cannot be submitted, for example
     * because every matching deployment has an unfinished instance.
     * Cost: 20 units (submit). task.create is free.
     */
    const submitMapReduce = (scriptId, params, deploymentId) => {
        try {
            const t = task.create({ taskType: task.TaskType.MAP_REDUCE, scriptId: scriptId });
            if (deploymentId) { t.deploymentId = deploymentId; }
            if (params) { t.params = params; } // keys are script parameter ids that already exist
            return { ok: true, taskId: t.submit(), reason: '' };
        } catch (e) {
            log.error('Map/Reduce submit failed', JSON.stringify({
                script: scriptId,
                deployment: deploymentId || '(any idle)',
                paramKeys: Object.keys(params || {}),   // keys only, never values
                name: e.name,
                message: e.message                       // FAILED_TO_SUBMIT_JOB_REQUEST_1: Failed to submit job request: {reason}
            }));
            return { ok: false, taskId: '', reason: e.name + ': ' + e.message };
        }
    };

    /** Submits a scheduled script deployment (must be Deployed and Not Scheduled). Cost: 20 units. */
    const submitScheduled = (scriptId, deploymentId, params) => {
        try {
            const t = task.create({
                taskType: task.TaskType.SCHEDULED_SCRIPT,
                scriptId: scriptId,
                deploymentId: deploymentId
            });
            if (params) { t.params = params; }
            return { ok: true, taskId: t.submit(), reason: '' };
        } catch (e) {
            log.error('Scheduled script submit failed', e.name + ': ' + e.message);
            return { ok: false, taskId: '', reason: e.name + ': ' + e.message };
        }
    };

    /** Exports a saved search to a File Cabinet file. Give fileId OR filePath, not both. Cost: 100 units. */
    const exportSavedSearch = (savedSearchId, target) => {
        const t = task.create({ taskType: task.TaskType.SEARCH });
        t.savedSearchId = savedSearchId;
        if (target.fileId) { t.fileId = target.fileId; } else { t.filePath = target.filePath; }
        return t.submit();
    };

    /** Starts a saved CSV import. mappingId is a saved import map. 25,000 record limit. Cost: 100 units. */
    const startCsvImport = (mappingId, csvFile) => {
        const t = task.create({ taskType: task.TaskType.CSV_IMPORT });
        t.mappingId = mappingId;
        t.importFile = csvFile; // a file.File or raw CSV text
        return t.submit();
    };

    /**
     * One status check. Free. Call it from a later request or run, not in a loop.
     * Returns { status, finished, failed, stage? }.
     */
    const getStatus = (taskId) => {
        const s = task.checkStatus({ taskId: taskId });
        const out = {
            status: s.status,
            finished: DONE.indexOf(s.status) !== -1,
            failed: s.status === task.TaskStatus.FAILED
        };
        if (s.stage) { out.stage = s.stage; } // present for Map/Reduce status objects
        return out;
    };

    return { submitMapReduce, submitScheduled, exportSavedSearch, startCsvImport, getStatus };
});
