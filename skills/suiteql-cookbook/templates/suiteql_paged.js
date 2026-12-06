/**
 * Fetch every row of a SuiteQL query, page by page.
 *
 * Library module: load it with define(['./suiteql_paged'], (paged) => { ... }).
 * The query needs a unique ORDER BY. Oracle requires a sort order for paged queries
 * so pages do not repeat or skip rows.
 *
 * Limits (Oracle): pageSize 5 to 1000, at most 1000 pages, at most 100,000 rows in total
 * unless SuiteAnalytics Connect is enabled. Each runSuiteQLPaged call costs 10 usage units.
 *
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 */
define(['N/query'], (query) => {
    const MAX_PAGE_SIZE = 1000;

    /**
     * @param {Object} options
     * @param {string} options.sql        SuiteQL text with ? placeholders
     * @param {Array} [options.params]    values for the placeholders
     * @param {string[]} options.columns  names for the selected columns, in SELECT order
     * @param {number} [options.pageSize] 5 to 1000, default 1000
     * @param {number} [options.maxRows]  stop after this many rows, default 100000
     * @returns {Object[]} rows as objects keyed by options.columns
     */
    function fetchAll(options) {
        const sql = options.sql;
        const params = options.params || [];
        const columns = options.columns;
        const pageSize = Math.min(options.pageSize || MAX_PAGE_SIZE, MAX_PAGE_SIZE);
        const maxRows = options.maxRows || 100000;
        const rows = [];

        const pageIterator = query.runSuiteQLPaged({
            query: sql,
            params: params,
            pageSize: pageSize
        }).iterator();

        pageIterator.each((page) => {
            page.value.data.iterator().each((row) => {
                const item = {};
                columns.forEach((name, index) => {
                    item[name] = row.value.getValue(index);
                });
                rows.push(item);
                return rows.length < maxRows;
            });
            return rows.length < maxRows;
        });

        return rows;
    }

    return { fetchAll: fetchAll };
});
