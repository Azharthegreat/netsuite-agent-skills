# What cannot be deleted, and what a delete leaves behind

## Rules stated in Oracle's pages
| Record | Rule | Alternative |
|---|---|---|
| Customer | Delete only if it has no associated records such as transactions or multiple subsidiaries. With the Compliance 360 SuiteApp, not if it has activity logs | Inactive checkbox. Any customer, including ones with transactions, can be inactivated |
| Transaction | Cannot delete if linked to other transactions (for example a paid invoice with a customer payment) or if in a closed accounting period (reopen the period first). Do not delete transactions that are part of a match on Reconcile Account Statement | Void, or close linked transactions |
| Transaction (delete option) | Delete appears only when the Void Transactions Using Reversing Journals preference is not set and the role has Full access to the type | Void by reversing journal if that preference is on |
| Account | Must have no activity. Accounts NetSuite needs (such as the non-posting Sales Order account) cannot be deleted. Accounts reports depend on cannot be deleted. Associated child entities or transactions produce a warning and must be deleted first | Inactive. Move balance to another account first |
| Case, event, phone call, task, report, web site redirect, file | Mass delete exists. Needs the Mass Updates permission plus the type's permission level | Inactivate where offered (cases, files and others have an Inactivate mass update) |
| File | Files removed by the Delete Files mass update cannot be recovered | Inactivate |

## Community reasons a custom record will not delete (not Oracle documentation)
A forum article lists: role without delete permission, references from transactions, parent or child records, saved searches, workflows, scripts, records from bundles or SuiteApps, and scripts that block the delete on purpose. Treat as a checklist of things to look at, not as a statement of NetSuite rules.

## What a delete leaves behind
- Transaction: NetSuite does not retain its details. The audit trail records that it was deleted. If Use Deletion Reason is on, a reason is recorded.
- Classic System Notes: kept for an existing record and removed only when the record is deleted. They are not kept for deleted records.
- System Notes v2 (supported record types only): never deleted, even when the record is deleted. A Delete action appears.
- Deleted Record search: a deletion log with basic information for certain record types only. Search it from Reports > New Search > Deleted Record for records on the old data source. Records on the new analytics data source need a SuiteQL query and the NetSuite Data Intelligence feature (Oracle). Oracle's page lists the tracked record types.
- No retention period for these logs is stated in the pages read. Do not promise one.

## Dependency check queries (starting points, verify column names in your account)
Customers with transactions:
```sql
SELECT c.id, c.entityid, COUNT(t.id) AS txn_count
FROM customer c
LEFT JOIN transaction t ON t.entity = c.id
WHERE c.id IN (123, 456)
GROUP BY c.id, c.entityid
ORDER BY txn_count DESC
```
Linked transactions for one transaction:
```sql
SELECT nl.previousdoc, nl.nextdoc, nl.linktype
FROM nexttransactionlink nl
WHERE nl.previousdoc = 123 OR nl.nextdoc = 123
```
Run these read-only in sandbox first. Table and column names (`nexttransactionlink`, `previousdoc`, `nextdoc`) come from the analytics data source and are not verified here. Check them in the Records Catalog or Oracle's SuiteQL records reference.
