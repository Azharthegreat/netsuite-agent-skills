# Testing a Custom GL Lines plug-in

Do all of this in a sandbox. Stop and ask the user before enabling anything in production.

1. Role: create a custom role with the SuiteScript permission for Execute As Role. Oracle suggests a test role you can bundle with the implementation.
2. Status Testing makes the implementation accessible only to its owner. Test as the owner first, then Released.
3. Enable at Customization > Plug-ins > Manage Plug-ins.
4. For each configured transaction type, create a transaction, open Actions > GL Impact, and check:
   - lines appear, the Custom Script column names your implementation, debits equal credits
   - the amount, account and memo match the expected values
5. Edge cases:
   - blank and zero driver field: no custom lines, transaction saves
   - negative or text value in the driver field
   - two decimals and rounding
   - several line items, multiple subsidiaries
6. Multi-Book: check each accounting book. Lines with `isBookSpecific` false should appear in secondary books. Check mapping rules.
7. Edit the transaction: change the amount, save, read GL Impact again. Delete a test transaction. Void one.
8. Period: try a locked period and a closed period, with and without Run in Closed Periods, and with and without Effective Date and End Date.
9. Entities: use an entity on a custom line, then try one in another subsidiary or currency.
10. Custom segments: the segment exists, is active, impacts GL, the executing role may set it, and the feature is on.
11. Asynchronous: set it, save, watch the pending message on GL Impact, then reread.
12. Usage: log remaining usage at the end of the function during testing. The limit is 1,000 units.
13. Search: run a Transaction search with the Custom GL filter.
14. Retest after every NetSuite release.

Errors
- A transaction that will not save usually has unbalanced custom lines, a missing account or amount, an id that does not exist, a statistical account, an account currency that matches neither the subsidiary base currency nor the transaction currency, or a custom segment problem. Read the Execution Log of the plug-in implementation (Log Level Debug while testing).
