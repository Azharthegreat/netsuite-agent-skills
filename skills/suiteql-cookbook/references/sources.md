# Sources

Oracle NetSuite Help Center (docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):
- query.runSuiteQL(options) (5,000 results, 10 units): section_157960542026.html
- query.runSuiteQLPaged(options) (page size, 1,000 pages, 100,000 results, sorting): section_157960586441.html
- SuiteQL.runPaged(options): section_157960491275.html
- Dataset.runPaged(options): section_158948363823.html
- SuiteQL in the N/query Module: section_157960623712.html
- Examples of Using SuiteQL in the N/query Module (paged iterator, Map/Reduce input, open sales order SQL):
  section_158039627694.html
- Executing SuiteQL Queries Through REST Web Services (Prefer: transient, 100,000 results, bound params):
  section_157909186990.html
- Use Case for Finding IDs of Roles Assigned to an Employee: section_0210124841.html
- SuiteQL Limitations and Exceptions: section_156257796125.html
- SuiteQL Performance and Best Practices: article_0824094533.html
- SuiteQL Supported and Unsupported Functions: section_158513731864.html
- SuiteQL Syntax and Examples: section_156257790831.html
- SuiteQL Join Types: section_160045092035.html
- BUILTIN.CONSOLIDATE article_1029114527.html, BUILTIN.DF article_1029114613.html
- Optimize Search and Performance Reporting (contains vs starts with): subsect_12113338955.html

Tim Dietrich (timdietrich.me/blog/): netsuite-suiteql-querying-transactions,
netsuite-suiteql-accounts-receivable-aging (recipe 9), netsuite-suiteql-transaction-statuses (sales order
status letters), netsuite-suiteql-employees-supervisors-roles-permissions (recipes 26 to 28).

CData SuiteQL table reference (cdn.cdata.com/help/), third-party column lists for transaction,
transactionline, transactionaccountingline, customer, item, inventoryitemlocations, account,
accountingperiod, employee, vendor, scriptdeployment, customrecordtype, systemnote, file, supportcase.

Third-party and community, used for single facts and marked "verify" where relevant:
- Anchor Group, "SuiteQL queries: paged and unpaged results" (5,000 row cap, page size 5 to 1,000).
- Oracle community threads on empty pages from runSuiteQLPaged and on errors for
  `quantityonorder` and `quantityavailable` with multiple locations.
- Workato NetSuite REST connector docs (REST limit maximum 1,000).

Not verified: execution of any recipe against a live account, purchase order status letters, the
`recordtypeid` values of `systemnote`, `TO_CHAR` on dates, `SUM(BUILTIN.CONSOLIDATE(...))`,
and the permission names for each record type.
