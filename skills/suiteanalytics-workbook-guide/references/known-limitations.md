# Known limitations in SuiteAnalytics Workbook

From Oracle's "Known Limitations in SuiteAnalytics Workbook" page (18 items at the time of reading). Oracle updates this list, so reread it before relying on an item.

1. CSV injection formatting: exported text is wrapped in double quotes, values beginning with `-`, `+`, `=`, `@`, tab or end-of-line get a leading apostrophe. Also applies to exports through SuiteScript and SuiteQL.
2. Audit trail and execution log record types contain data only from 2019.2 and earlier.
3. Measure-based filters cannot be applied to date or text fields aggregated as Min or Max in a pivot.
4. Some ad blockers stop pivots and charts from being created or data from loading. Allow-list NetSuite.
5. If a field change invalidates a criteria filter, that filter cannot be edited.
6. Employee center or partner center roles with Workbook access may not see the Analytics menu.
7. Dataset Builder filters based on custom duration values do not work as expected.
8. When querying the analytics data source with SuiteScript you cannot filter by record types such as invoice.
9. With several pivots or charts, the arrows to switch between them do not always show.
10. See item 4 (data loading).
11. Dataset Builder search covers only record types a few joins from the root. Use Show more results.
12. With several languages, edits to visualization text are saved as separate translation collections.
13. Collection and string IDs in Manage Translation are not editable.
14. A dataset cannot be manually disconnected from a workbook once connected.
15. Table Views cannot be created on linked datasets.
16. Several fields with the same ID but different join paths can cause problems when creating dataset links.
17. CLOB data is not available in cached response mode.
18. Sorting on a CLOB field evaluates only the first 250 characters.

## Related limits from other Oracle pages
- Joining more than ten record types can hurt performance (Defining a Dataset).
- Dataset link definitions belong to the workbook where they were created (Custom Workbooks and Datasets).
- Conditional formatting is not available on datasets (same page).
- SuiteQL: mixing SQL-92 and Oracle syntax in one query is not allowed, and Oracle recommends Oracle syntax to avoid time-outs (SuiteQL Limitations and Exceptions).
- Oracle's pages do not state numeric limits for rows, columns, cells, pivots or charts per workbook. Do not quote one. Test with your data volume.
