# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4098351672.html : Performing Mass Deletes (list of mass deletes, permissions, steps, files not recoverable)
- section_N669340.html : Available Mass Updates (delete mass updates by category, Inactivate mass updates)
- section_3740606757.html : Deleting Cases (mass update, no limit stated, merge instead of delete)
- section_N563543.html : Voiding, Deleting, or Closing Transactions (void, delete rules, closed period, linked transactions, reconciliation)
- section_1515598204.html : Inactivating or Deleting Customers
- section_N490731.html : Inactivating Records (effects, search visibility)
- section_N1444958.html : Deleting Accounts and Making Accounts Inactive
- section_4267283372.html : record.delete(options) (type and id, units 20 / 4 / 10, client and server, promise client only)
- section_4031815869.html : Searching for Deleted Records (deletion log, tracked record types, data sources)
- section_N673560.html : Searching System Notes (system notes removed with deleted records, v2 never deleted)
- article_160225379741.html : System Notes and System Notes v2 (deleted records handling)
- section_4460452911.html and section_4557193103.html : Mass Update script type and entry points
- article_0127092747.html : Batch Operations (REST DELETE collection, 100 records)

Community and third-party (single facts, marked unverified below): Oracle community thread on mass delete of transactions stopping at 1,000, and a custom record "cannot be deleted" article.

## Not verified

- A per-run record cap for mass delete. Oracle's page states none. One community report says 1,000.
- Whether `record.delete` and Mass Update deletes run User Event scripts and workflows. Test in sandbox.
- The tables and columns in the dependency queries (`nexttransactionlink`, `previousdoc`, `nextdoc`, `transaction.entity`). Not checked against Oracle's records reference.
- Retention period of the deletion log and of the audit trail entry for a deleted transaction.
- Which record types allow Delete when the Void Transactions Using Reversing Journals preference is set. Oracle says only certain types can be voided then.
- Behaviour of the Map/Reduce template in a live account. Not run against NetSuite.
