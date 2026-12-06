# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- chapter_1544122127.html : Custom Workbooks and Datasets (dataset vs workbook, owner/Analytics Administrator edit rule, currency conversion from 20.1, conditional formatting, link definitions per workbook)
- section_158874665729.html : Getting Started with SuiteAnalytics Workbook (Analytics tab, Analytics Administrator, Cached Data, differences from saved searches, N/query)
- section_1544122173.html : Defining a Dataset (steps, ten joins performance note, save order, export options)
- section_1548791727.html : Data Duplication Based on Record Joins (one-to-many, many-to-many, aggregation errors, filter-caused duplication)
- section_158042187611.html : Workbook Pivot Tables (measures, dimensions, filters, conditional formatting, CSV export exclusions)
- article_162627392718.html : Dataset Linking in SuiteAnalytics Workbook (requirements, pivot and chart only)
- section_1551206597.html : Known Limitations in SuiteAnalytics Workbook (18 items)
- section_1531766899.html : Accessing and Sharing Workbooks and Datasets (permissions that still apply, Exports Lists for CSV export)
- section_0801122218.html : Sharing Workbooks and Datasets (Share steps, recipients cannot edit the original)
- section_1536693720.html : The Analytics Administrator Permission (as read in search results: edit, share, delete others' items, deleted items irretrievable, needs the SuiteAnalytics Workbook permission too)
- article_161398993205.html : Formula Fields and Calculated Measures (row level vs aggregated)
- section_1544128605.html : Formula Fields
- section_158618649135.html : The Analytics Data Source and SuiteAnalytics Workbook (not all fields ported, Records Catalog)
- section_156257796125.html : SuiteQL Limitations and Exceptions

## Not verified

- Numeric limits on rows, columns or cells for datasets, pivots and charts. Oracle's pages read do not state any.
- That a formula field cannot reference another formula field and that aggregate and non-aggregate functions cannot be mixed. Taken from a search summary of Oracle's Formula Fields page. Confirm on that page.
- Whether sharing offers view-only versus edit levels. The pages read describe only that recipients cannot edit the originals.
- How saved search joins compare with workbook joins in depth. The "judgement" rows in `workbook-vs-search-vs-suiteql.md` are not Oracle statements.
- The exact permission list for the SuiteAnalytics Workbook permission and its level. Check Setup > Users/Roles > Manage Roles in your account.
