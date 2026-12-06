# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4460460309.html : SuiteScript 2.1 Bundle Installation Script Type (no audience, always Administrator, failure stops the process, custom modules not supported, sample using runtime.isFeatureInEffect)
- section_4556570505.html : SuiteScript 2.1 Bundle Installation Script Entry Points and API (the five entry points)
- section_4460629132.html : beforeInstall(params) (params.version string, scheduled script calls not supported)
- section_4460460346.html : afterInstall(params) (params.version string, since 2016.1)
- section_4460628990.html : afterUpdate(params) (params.fromVersion, params.toVersion)
- section_4460629231.html : beforeUninstall(params) (params.version string, the version being uninstalled, scheduled script calls not supported)
- section_158092073813.html : SuiteScript 2.1 Bundle Installation Script Reference (typical uses, Execute as Role Administrator, Released status, scheduled scripts only from afterInstall and afterUpdate, 10,000 units, one deployment per bundle; prints the update params in lower case)
- section_N3377481.html : Using Bundle Installation Scripts (runs even when scripting is not enabled in the target, association on Step 1 Bundle Basics, library script files included automatically)
- section_158134526570.html : Setting Up a Bundle Installation Script (script file with at least one entry point, five setup steps)
- section_N3351480.html : Script Type Usage Unit Limits (Bundle Installation 10,000, SDF Installation 10,000)
- article_160098628783.html : Differences Between SuiteScript 1.0 and SuiteScript 2.x Script Types
- section_1544719586.html : SuiteScript 2.1 SDF Installation Script Type (similar to the bundle script, for SuiteApps built with SDF)
- section_156383279814.html : run(scriptContext) for the SDF Installation script (fromVersion null on a new installation, toVersion)
- section_156383080904.html and subsect_156502661150.html : SDF Installation Script Entry Points and API, SDF Installation Script Requirements (linked from the type page, not read in detail)
- section_4296359529.html : N/runtime Module (isFeatureInEffect)
- section_4243803203.html : error.create(options)

## Not verified

- Whether work done by `afterInstall` or `afterUpdate` is rolled back when it throws. Oracle's pages used say only that a failure stops the process.
- The exact text an installer sees for an error created with `error.create` versus a thrown string. Oracle's sample throws a string.
- Whether the lower-case `toversion` and `fromversion` spellings are still passed in any account. The per-entry-point pages use `version`, `fromVersion` and `toVersion`. The template reads both.
- `afterUninstall`: the type page's trigger table lists "After uninstall", the entry point reference does not. Treated as not available.
- Feature ids other than the one in Oracle's sample. Check each id in your account.
- Oracle's pages used do not say the bundle installation script is deprecated or replaced by the SDF installation script.
- Sandbox behaviour for bundle installs in your account type.
