# Sources

Oracle NetSuite Help Center (docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):
- Optimize Search and Performance Reporting (contains replacement, limited time range, system notes,
  scheduled searches, 2 a.m. Pacific schedule, concurrent runs): subsect_12113338955.html
- Analyzing Search Performance (APM SuiteApp dashboards): section_1508294507.html
- Formulas in Searches (calculated at run time, no mixing aggregate and non-aggregate, Formula (Text) vs
  HTML): article_5143710889.html
- Using Expressions in Search Criteria: section_N647582.html
- Search Result Limits (1,000 and 4,000): section_N3352288.html
- search.ResultSet (4,000 results, 4,000 bytes text columns): section_4345767679.html
- Search.runPaged(options) (page size 5 to 1,000, 1,000 pages, 5 units, sort order): section_4486596158.html
- query.runSuiteQL(options): section_157960542026.html
- query.runSuiteQLPaged(options): section_157960586441.html
- SuiteQL Performance and Best Practices: article_0824094533.html
- SuiteQL in the N/query Module: section_157960623712.html
- Executing SuiteQL Queries Through REST Web Services (100,000 results): section_157909186990.html

Oracle community SuiteTips: "Best practices to reduce saved search load times", "Use formula fields as
criteria in saved searches", "Use main line correctly in transaction searches" (used for the main line
statement; the page itself could not be fetched, the statement comes from its search summary).

Third-party, used only for hints marked "measure": Houseblend and Six Lakes Consulting articles on saved
search optimization (formulas that reference several joined fields are costly).

Not verified: a list of indexed fields for saved search filters (none published), the speed effect of any
single change (it depends on the account), the `PagedData.fetch` argument form (Oracle's pages differ).
