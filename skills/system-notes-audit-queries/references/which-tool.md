# Which audit tool answers which question

| Question | Tool | Path (Oracle) | Notes |
|---|---|---|---|
| What changed on this record? | System Notes subtab on the record | A System Notes subtab on records and settings pages (v1). v2: a System Notes link at the upper right of supported record pages | Needs access to the record plus the Notes Tab permission. Filter by Field |
| What changed on any record of this type? | Audit trail link | Link at the top of most list pages | A predefined search of system notes for the record type |
| Who entered or edited this transaction? | Transaction Audit Trail | Transactions > Management > View Audit Trail | Default roles: CEO, CEO (Hands Off), CFO, Support Administrator. Custom roles need the audit trail permission |
| Changes across record types, with my own filters | System Note search | Reports > New Search > System Note (simple, advanced, saved) | Filters cover user, role, date and time, type, field, old value, context, new value. Can email results as a saved search |
| Customers (or other records) with a field change, in one search | Record search with System Notes fields joined in | Defining an Advanced Search | Supported for contact, customer, employee, issue, item, project, opportunity, partner, transaction and vendor |
| Everything, filtered in SQL | SuiteQL on `systemnote` | N/query or REST SuiteQL | Needs Administrator or System Notes for Analytics and REST permission, else own changes only. Always window by date |
| Analysis with pivots | Dataset with System Note as root | Dataset Builder | Fields listed in the System Note dataset page |
| System Notes v2 records | System Notes v2 workbook | Dedicated workbook | v2 records are kept after delete |
| Deleted records | Deleted Record search | Reports > New Search > Deleted Record | Some record types only, basic information. New analytics data source records need SuiteQL and NetSuite Data Intelligence |
| Configuration and feature changes | System Note search | Record Type = Enable Features | Company Information, General Preferences, Enable Features, Accounting Lists, Tax Setup are logged |
| Who logged in, from where | Login Audit Trail | Setup > Users/Roles > View Login Audit Trail (one Oracle page also gives it under User Management, verify) | IP at session start only. Filters: IP, user, date range, role. Advanced: formulas, joins to Role and Employee. Can be saved and emailed |
| Who ran or exported a saved search | Saved search audit log | Audit Trail for Saved Searches, Reports and Schedules | Last 60 days |
| What did a script do | Script Execution Log | Deployment's Execution tab or Customization > Scripting > Script Execution Log (verify path) | See `netsuite-script-log-triage` |

## Permissions that block people
- Notes Tab (List permission): to see System Notes on a record.
- System Notes for Analytics and REST, or Administrator: to query all notes through SuiteQL or analytics.
- View Login Audit Trail: the Administrator role has it by default (search summary of Oracle's pages). Add it to a role that needs it.
- A non-Administrator may see only notes they authored in the UI and in scripting (System Note record page). Run the same query as an Administrator to compare.

## Type values
System Notes record the kind of change: for example create, change, set, unset, delete (v2 groups changes as create, change, delete, set, update, unset). Oracle's pages read do not give a full list for v1, so look at distinct `type` values in your account.
