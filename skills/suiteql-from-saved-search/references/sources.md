# Sources

Oracle NetSuite Help Center (docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):
- SuiteQL Limitations and Exceptions: section_156257796125.html
- SuiteQL Performance and Best Practices: article_0824094533.html
- SuiteQL Supported and Unsupported Functions: section_158513731864.html
- SuiteQL Supported Built-in Functions: article_161950565221.html
- BUILTIN.CONSOLIDATE: article_1029114527.html
- BUILTIN.DF: article_1029114613.html
- BUILTIN.CURRENCY_CONVERT: article_1029114601.html
- BUILTIN.PERIOD: article_1029114816.html
- BUILTIN.RELATIVE_RANGES: article_1029114825.html
- SuiteQL Join Types: section_160045092035.html
- SuiteQL Syntax and Examples: section_156257790831.html
- SuiteQL in the N/query Module: section_157960623712.html
- Examples of Using SuiteQL in the N/query Module (workbook to SuiteQL, open sales order SQL): section_158039627694.html
- query.runSuiteQL(options): section_157960542026.html
- Using Expressions in Search Criteria: section_N647582.html
- Formulas in Searches: article_5143710889.html
- Optimize Search and Performance Reporting: subsect_12113338955.html

Tim Dietrich (timdietrich.me/blog/): netsuite-suiteql-querying-transactions,
netsuite-suiteql-accounts-receivable-aging, netsuite-suiteql-transaction-statuses,
netsuite-suiteql-employees-supervisors-roles-permissions.

CData SuiteQL table reference (cdn.cdata.com/help/): pages for transaction, transactionline,
transactionaccountingline, customer, vendor, employee, item, inventoryitemlocations, account,
accountingperiod, subsidiary, location, department, classification, contact, scriptdeployment,
customrecordtype, systemnote, file, supportcase. Third-party, can lag a release.

Not verified: status letters for transaction types other than sales orders, the `TO_CHAR` date format on
dates, `CURRENT_DATE` time zone behaviour, the table name pattern for custom records, and whether
`customer` has a subsidiary column in your account. Each is marked "verify" where used.
