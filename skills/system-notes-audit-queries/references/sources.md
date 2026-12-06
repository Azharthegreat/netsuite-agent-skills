# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- chapter_158644279544.html : System Notes Overview (what is logged, financial configuration changes, who can view, v1 and v2)
- article_160225379741.html : System Notes and System Notes v2 (differences, Deleted Record search, search paths)
- section_1500043125.html : System Note record (search type, scripting support, non-administrators see own notes)
- subsect_79110714909.html : System Note Dataset in SuiteAnalytics (fields, `{linetransactionid#raw}`, SuiteQL mention)
- section_N673560.html : Searching System Notes (Reports > New Search > System Note, retention behaviour, delete behaviour)
- chapter_4774167775.html : Auditing Data Changes Using Searches (record search join, audit trail link, transaction audit trail, Type = Change formula, 60-day saved search log, permissions)
- section_4577281258.html : Auditing Primary Data and Configuration Changes in NetSuite (context field, audit trails)
- section_159232884029.html : System Notes Terminology (Notes Tab permission, audit trail defaults)
- section_4031815869.html : Searching for Deleted Records (deletion log, data sources)
- section_N324233.html : Login Audit Trail Overview (IP at session start, filters, saved search, path)
- section_159282412990.html : Logout Entries in the Login Audit Trail (logout creates an entry, timeouts do not; from search summary)
- section_156257796125.html : SuiteQL Limitations and Exceptions
- section_N3351480.html : Script Type Usage Unit Limits (for query cost context)

Third-party (column names and examples only): Tim Dietrich, "NetSuite SuiteQL System Notes Auditing" (timdietrich.me/blog/netsuite-suiteql-system-notes-auditing). CData's `systemnote` table reference (cdn.cdata.com/help/).

## Not verified

- The SuiteQL column list of `systemnote`. Oracle's pages read give field names for the dataset only. The lowercase names in the SQL file come from third parties.
- Record type id values. Oracle's RecordRef typeIds and the third-party examples do not match each other.
- The list of Context and Type values. Not found in Oracle's pages read.
- Which user a script-driven change is attributed to.
- Retention of the Login Audit Trail and of Execution Log entries. Not stated in the pages read.
- Whether any changes are not logged. Oracle's overview page does not list exceptions.
- The exact location of the System Notes subtab on each record type. Pages differ (System Information versus General subtab).
- Whether a non-Administrator with the Notes Tab permission sees only their own notes on a record. The Overview page says so, while the System Note record page says anyone with view access to the record can view its notes. Test with your role.
- The permission name for viewing the Login Audit Trail, apart from the Administrator default.
- Whether the queries were run. They were not run against a live account.
