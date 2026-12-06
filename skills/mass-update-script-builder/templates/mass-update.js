/**
 * @NApiVersion 2.1
 * @NScriptType MassUpdateScript
 * @NModuleScope SameAccount
 *
 * Mass Update template: sets one body field on each record the mass update selects.
 *
 * Script parameters to create on the script record (values are set on the deployment):
 *   custscript_example_mu_field    Free-Form Text   Field id to change, for example salesrep
 *   custscript_example_mu_value    Free-Form Text   New value as the field expects it (internal id for a list field)
 *   custscript_example_mu_dryrun   Checkbox         When ticked, only logs what would change
 *
 * Deployment: Applies To = the record type the mass update targets. Status = Testing until verified.
 * Audience on the deployment and on the mass update must match, or the script does not run.
 *
 * Running this in production writes to many records and cannot be stopped or undone.
 * Test in sandbox, then ask for an explicit yes, then run on 3 to 5 records first.
 */
define(['N/record', 'N/runtime', 'N/search', 'N/log'], (record, runtime, search, log) => {

    // Oracle does not document what happens to the rest of the run when each() throws.
    // false = log and continue. true = rethrow. Test both in sandbox with one deliberately bad record.
    const RETHROW_ON_ERROR = false;

    /** Checkbox parameters can arrive as a boolean or as 'T'. Accept both. */
    const isTicked = (v) => v === true || v === 'T';

    /** NetSuite calls this once per record in the mass update. */
    const each = (params) => {
        const script = runtime.getCurrentScript();
        const fieldId = script.getParameter({ name: 'custscript_example_mu_field' });
        const newValue = script.getParameter({ name: 'custscript_example_mu_value' });
        const dryRun = isTicked(script.getParameter({ name: 'custscript_example_mu_dryrun' }));

        try {
            if (!fieldId || newValue === null || newValue === undefined || newValue === '') {
                // Fail the same way for every record, with a message that names the cause.
                throw new Error('Script parameters custscript_example_mu_field and custscript_example_mu_value must be set on the deployment.');
            }

            // Read the current value without loading the whole record (1 unit).
            const current = lookupCurrent(params.type, params.id, fieldId);

            // Idempotent: a second run over the same records changes nothing.
            if (String(current) === String(newValue)) {
                log.debug('Skipped, already set', params.type + ' ' + params.id);
                return;
            }

            if (dryRun) {
                log.audit('Dry run, would change', JSON.stringify({
                    type: params.type, id: params.id, field: fieldId, from: current, to: newValue
                }));
                return;
            }

            // submitFields: 10 units on a transaction, 5 on other standard records, 2 on custom records.
            // record.load + save would cost 30, 15 and 6 for the same change.
            record.submitFields({
                type: params.type,
                id: params.id,
                values: { [fieldId]: newValue }
            });

            log.audit('Updated', JSON.stringify({ type: params.type, id: params.id, field: fieldId, from: current, to: newValue }));
        } catch (e) {
            log.error('Mass update failed for ' + params.type + ' ' + params.id, JSON.stringify({
                name: e.name,
                message: e.message
            }));
            if (RETHROW_ON_ERROR) {
                throw e;
            }
        }
    };

    /**
     * Returns the stored value of one body field. search.lookupFields returns a list field as
     * an array of { value, text }, so reduce it to the internal id for comparison.
     */
    const lookupCurrent = (type, id, fieldId) => {
        const result = search.lookupFields({ type: type, id: id, columns: [fieldId] });
        const raw = result[fieldId];
        if (Array.isArray(raw)) {
            return raw.length ? raw[0].value : '';
        }
        return raw;
    };

    return { each };
});
