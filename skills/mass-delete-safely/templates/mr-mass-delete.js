/**
 * Mass delete from a saved search, with a dry run and a CSV log.
 * Placeholders only. Test in sandbox. Ask before any production run.
 *
 * Script parameters (create on the script record):
 *   custscript_example_del_search  Free-form text: saved search internal id or script id
 *   custscript_example_del_type    Free-form text: record type id, for example customrecord_example
 *                                  or a record.Type value such as salesorder. Leave empty to use
 *                                  the type returned by the search row (verify it matches a
 *                                  record.Type value in your account)
 *   custscript_example_del_dryrun  Checkbox: when checked nothing is deleted. Default it checked
 *   custscript_example_del_folder  List/Record, Folder: File Cabinet folder for the CSV log
 *
 * @NApiVersion 2.1
 * @NScriptType MapReduceScript
 * @NModuleScope SameAccount
 */
define(['N/search', 'N/record', 'N/runtime', 'N/file', 'N/log'], (search, record, runtime, file, log) => {

    const PARAM = {
        SEARCH: 'custscript_example_del_search',
        TYPE: 'custscript_example_del_type',
        DRY_RUN: 'custscript_example_del_dryrun',
        FOLDER: 'custscript_example_del_folder'
    };

    const getParams = () => {
        const script = runtime.getCurrentScript();
        return {
            searchId: script.getParameter({ name: PARAM.SEARCH }),
            type: script.getParameter({ name: PARAM.TYPE }),
            dryRun: script.getParameter({ name: PARAM.DRY_RUN }) !== false &&
                script.getParameter({ name: PARAM.DRY_RUN }) !== 'F',
            folder: script.getParameter({ name: PARAM.FOLDER })
        };
    };

    /**
     * The saved search must return the internal ids to delete and nothing else, one row per record.
     * For a transaction search set Main Line = true (or use a summary search grouped on Internal ID):
     * a line-level search returns the same id once per line, and each extra row then fails or races
     * another map call deleting the same record.
     */
    const getInputData = () => {
        const p = getParams();
        if (!p.searchId) {
            throw new Error('MISSING_PARAMETER: ' + PARAM.SEARCH);
        }
        log.audit('mass delete start', JSON.stringify({ search: p.searchId, dryRun: p.dryRun }));
        return search.load({ id: p.searchId });
    };

    /** One record per map call. A failure is written to the output, it does not stop the run. */
    const map = (context) => {
        const p = getParams();
        const row = JSON.parse(context.value);
        const id = row.id;
        const type = p.type || row.recordType;

        if (!id || !type) {
            context.write({ key: String(id || 'unknown'), value: JSON.stringify({ id: id, type: type, status: 'SKIPPED', message: 'missing id or type' }) });
            return;
        }

        if (p.dryRun) {
            context.write({ key: String(id), value: JSON.stringify({ id: id, type: type, status: 'DRYRUN', message: '' }) });
            return;
        }

        try {
            record.delete({ type: type, id: id });
            context.write({ key: String(id), value: JSON.stringify({ id: id, type: type, status: 'DELETED', message: '' }) });
        } catch (e) {
            context.write({ key: String(id), value: JSON.stringify({ id: id, type: type, status: 'FAILED', message: e.name + ': ' + e.message }) });
        }
    };

    const csvCell = (v) => '"' + String(v === undefined || v === null ? '' : v).replace(/"/g, '""') + '"';

    const summarize = (context) => {
        const p = getParams();
        const totals = { DELETED: 0, FAILED: 0, DRYRUN: 0, SKIPPED: 0 };
        const failuresByMessage = {};
        const lines = ['id,type,status,message'];

        context.output.iterator().each((key, value) => {
            const r = JSON.parse(value);
            totals[r.status] = (totals[r.status] || 0) + 1;
            if (r.status === 'FAILED') {
                failuresByMessage[r.message] = (failuresByMessage[r.message] || 0) + 1;
            }
            lines.push([r.id, r.type, r.status, r.message].map(csvCell).join(','));
            return true;
        });

        if (context.inputSummary.error) {
            log.error('input error', context.inputSummary.error);
        }
        context.mapSummary.errors.iterator().each((key, error) => {
            log.error('map error ' + key, error);
            return true;
        });

        let logFileId = null;
        if (p.folder && lines.length > 1) {
            logFileId = file.create({
                name: 'mass-delete-log-' + new Date().getTime() + '.csv',
                fileType: file.Type.CSV,
                contents: lines.join('\n'),
                folder: Number(p.folder)
            }).save();
        }

        log.audit('mass delete done', JSON.stringify({
            dryRun: p.dryRun,
            totals: totals,
            failuresByMessage: failuresByMessage,
            logFileId: logFileId
        }));
    };

    return { getInputData: getInputData, map: map, summarize: summarize };
});
