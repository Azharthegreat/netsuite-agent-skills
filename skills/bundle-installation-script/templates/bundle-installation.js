/**
 * @NApiVersion 2.1
 * @NScriptType BundleInstallationScript
 *
 * Bundle Installation template. Self-contained on purpose: custom modules are not supported in
 * bundle installation scripts. Shared code belongs in a library script file listed on the script record.
 *
 * Deployment: Execute As Role = Administrator, Status = Released (Testing while debugging).
 * Governance: 10,000 usage units per execution. Runs as Administrator in the target account.
 *
 * Params (Oracle SuiteScript 2.1 entry point pages):
 *   beforeInstall / afterInstall : params.version
 *   beforeUpdate  / afterUpdate  : params.fromVersion, params.toVersion
 *   beforeUninstall              : params.version (the version being uninstalled)
 * One Oracle reference page prints the update params in lower case, so both spellings are read.
 *
 * Throwing from any entry point stops the install, update or uninstall.
 * Keep every setup step safe to run twice: Oracle does not document a rollback.
 */
define(['N/runtime', 'N/error', 'N/log'], (runtime, error, log) => {

    // Feature ids the bundle needs. Replace with the ids your bundle depends on
    // (verify each id in your account). TIMEOFFMANAGEMENT is the id used in Oracle's sample.
    const REQUIRED_FEATURES = ['TIMEOFFMANAGEMENT'];

    /** Compares dotted version strings such as '1.9.0' and '1.10'. Returns -1, 0 or 1. */
    const compareVersions = (a, b) => {
        const pa = String(a || '0').split('.').map((n) => parseInt(n, 10) || 0);
        const pb = String(b || '0').split('.').map((n) => parseInt(n, 10) || 0);
        const len = Math.max(pa.length, pb.length);
        for (let i = 0; i < len; i += 1) {
            const x = pa[i] || 0;
            const y = pb[i] || 0;
            if (x < y) { return -1; }
            if (x > y) { return 1; }
        }
        return 0;
    };

    /** Throws when a required feature is off, which stops the install or update. */
    const checkPrerequisites = () => {
        const missing = REQUIRED_FEATURES.filter((feature) => !runtime.isFeatureInEffect({ feature: feature }));
        if (missing.length) {
            throw error.create({
                name: 'EXAMPLE_PREREQUISITE_MISSING',
                message: 'Turn on these features, then try again: ' + missing.join(', '),
                notifyOff: true
            });
        }
    };

    const versionsOf = (params) => ({
        from: params.fromVersion !== undefined ? params.fromVersion : params.fromversion,
        to: params.toVersion !== undefined ? params.toVersion : params.toversion,
        installing: params.version
    });

    const beforeInstall = (params) => {
        log.audit('beforeInstall', 'installing version ' + params.version);
        checkPrerequisites();
    };

    const afterInstall = (params) => {
        log.audit('afterInstall', 'installed version ' + params.version);
        // Seed data here. Check for existing rows first so a repeat run changes nothing.
        // A scheduled script may be started from here (not from the before* entry points).
    };

    const beforeUpdate = (params) => {
        const v = versionsOf(params);
        log.audit('beforeUpdate', 'from ' + v.from + ' to ' + v.to);
        checkPrerequisites();
    };

    const afterUpdate = (params) => {
        const v = versionsOf(params);
        log.audit('afterUpdate', 'from ' + v.from + ' to ' + v.to);

        // Run each upgrade step only when the installed version is below the step's version.
        if (compareVersions(v.from, '2.0.0') < 0) {
            // Example step for installs older than 2.0.0. Count units: 10,000 for the whole run.
            log.audit('afterUpdate', 'running upgrade step for versions below 2.0.0');
        }
    };

    const beforeUninstall = (params) => {
        log.audit('beforeUninstall', 'uninstalling version ' + params.version);
        // Reset settings or remove data tied to the bundle. Do not delete customer data without asking.
    };

    return { beforeInstall, afterInstall, beforeUpdate, afterUpdate, beforeUninstall };
});
