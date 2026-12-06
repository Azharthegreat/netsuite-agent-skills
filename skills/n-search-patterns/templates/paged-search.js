/**
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 *
 * Custom module (no @NScriptType): search helpers. Load with
 *   define(['./example_search_helper'], (helper) => { ... })
 * Adjust the path to where you store the file.
 *
 * Costs (Oracle governance table): search.create none, Search.run none, search.load 5,
 * runPaged 5, PagedData.fetch 5 per page, ResultSet.each 10, getRange 10, lookupFields 1.
 */
define(['N/search', 'N/log'], (search, log) => {

    const MAX_PAGE_SIZE = 1000; // Oracle: pageSize range is 5 to 1000, default 50

    /**
     * Runs a search with runPaged and calls handler(result) for every row.
     * The handler returns false to stop early.
     * Adds an internalid ascending sort as the last column, as Oracle says paging needs
     * a unique, unambiguous sort. Pass a search whose own sort columns come first.
     */
    const forEachPaged = (searchObj, handler, pageSize = MAX_PAGE_SIZE) => {
        searchObj.columns = searchObj.columns.concat([
            search.createColumn({ name: 'internalid', sort: search.Sort.ASC })
        ]);

        const pagedData = searchObj.runPaged({ pageSize });
        log.audit({ title: 'paged search', details: 'rows: ' + pagedData.count + ', pages: ' + pagedData.pageRanges.length });

        for (const pageRange of pagedData.pageRanges) {
            const page = pagedData.fetch({ index: pageRange.index }); // 5 units
            for (const result of page.data) {
                if (handler(result) === false) {
                    return;
                }
            }
        }
    };

    /** Example: active customers with a joined sales rep email. Replace type, filters and columns. */
    const buildCustomerSearch = () => search.create({
        type: search.Type.CUSTOMER,
        filters: [
            search.createFilter({ name: 'isinactive', operator: search.Operator.IS, values: false })
        ],
        columns: [
            search.createColumn({ name: 'entityid' }),
            search.createColumn({ name: 'email', join: 'salesrep' }),
            // Formula column: type is the column name, the expression is in `formula`.
            search.createColumn({ name: 'formulatext', formula: "{firstname} || ' ' || {lastname}", label: 'Full name' })
        ]
    });

    /** Loads a saved search by script id and adds a filter. search.load costs 5 units. */
    const loadSavedWithFilter = (savedSearchId, name, operator, values) => {
        const loaded = search.load({ id: savedSearchId });
        loaded.filters = loaded.filters.concat([
            search.createFilter({ name, operator, values })
        ]);
        return loaded;
    };

    /**
     * Reads body fields of one record for 1 unit. Select fields come back as { value, text }
     * (Oracle's sample shows an array). Normalise before use.
     */
    const lookupOne = (type, id, columns) => {
        const raw = search.lookupFields({ type, id: String(id), columns });
        const firstSelect = (v) => (Array.isArray(v) ? (v[0] ? v[0].value : null) : (v ? v.value : null));
        return { raw, firstSelect };
    };

    /** getRange for small, known-size sets only. Each call is 10 units and returns at most 1,000 rows. */
    const firstThousand = (searchObj) =>
        searchObj.run().getRange({ start: 0, end: 1000 });

    return { forEachPaged, buildCustomerSearch, loadSavedWithFilter, lookupOne, firstThousand };
});
