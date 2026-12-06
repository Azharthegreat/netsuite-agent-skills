# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_N490932.html : Duplicate Record Detection (record types, permissions, cross-subsidiary option, when detection runs, merge limits)
- section_N258211.html : Setting Up Duplicate Detection (feature, path, subtabs, permission, first search, merge rules, Entity Duplicate Resolution)
- bridgehead_N258228.html : Duplicate Detection Preferences (settings, fields to match on)
- section_N491111.html : Merging or Deleting Duplicate Records (permissions, tax registration, login access, what merge does, performance)
- bridgehead_4160068263.html : Manage Record Duplicates Page (options, groups, merge effects)
- section_1509542900.html : Merging Customer Records (steps, field-by-field, irreversible, OneWorld, Prolong Timeout)
- section_3744355188.html : Merging Large Numbers of Records (Mass Update merge, modes)
- section_3751045493.html : Prevent Duplicate Records (CSV import option, limits)
- section_158513731864.html : SuiteQL Supported and Unsupported Functions (COUNT, LOWER, NVL supported, LISTAGG unsupported)
- section_156257790831.html : SuiteQL Syntax and Examples (GROUP BY, HAVING, subqueries shown in examples)

Third-party: one vendor guide states that duplicates inside a single import file are not caught; no Oracle page confirms it, so treat it as "verify in your account".

## Not verified

- Whether Duplicate Detection runs for records created by SOAP, REST or SuiteScript.
- The OneWorld rules. Oracle's pages differ on cross-subsidiary merges and the cross-subsidiary detection setting.
- The enable-feature subtab: pages say Company subtab (Data Management) and General subtab (Data Management).
- The location and default of the Resolve Duplicates with Conflicting Login Access setting. The pages read name it but not the subtab.
- Default values for the detection preferences.
- How a merge treats contacts, notes and custom fields in detail.
- The `customer`, `vendor` and `contact` column names used in the SQL. Not run against a live account.
- Whether TRIM works in SuiteQL.
- The words excluded from matching. Oracle has a separate page not read.
