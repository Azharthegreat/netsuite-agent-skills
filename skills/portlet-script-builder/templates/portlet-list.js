/**
 * @NApiVersion 2.1
 * @NScriptType Portlet
 *
 * Simple List portlet: oldest open invoices, fewer columns in a side column.
 * Create the script record with Portlet Type = Simple List, then deploy.
 * A user adds it from Personalize > Standard Content > Custom Portlet > Set Up.
 *
 * Portlet limit: 1,000 units. The script runs on every dashboard load, so it caps rows
 * and selects only the columns it shows. Test in sandbox, with a limited role, in all three columns.
 */
define(['N/search', 'N/ui/serverWidget'], (search, serverWidget) => {

    const ROWS_SIDE = 5;
    const ROWS_CENTER = 10;

    const render = (params) => {
        const portlet = params.portlet;
        const isCenter = Number(params.column) === 2;
        portlet.title = isCenter ? 'Oldest Open Invoices' : 'Open Invoices';

        // Oracle's Edit/View sample keeps the link id as a visible column, so internalid is shown here.
        portlet.addColumn({
            id: 'internalid', label: 'ID',
            type: serverWidget.FieldType.TEXT, align: serverWidget.LayoutJustification.LEFT
        });
        portlet.addColumn({
            id: 'tranid', label: 'Number',
            type: serverWidget.FieldType.TEXT, align: serverWidget.LayoutJustification.LEFT
        });
        portlet.addColumn({
            id: 'entity', label: 'Customer',
            type: serverWidget.FieldType.TEXT, align: serverWidget.LayoutJustification.LEFT
        });
        if (isCenter) {
            portlet.addColumn({
                id: 'duedate', label: 'Due',
                type: serverWidget.FieldType.TEXT, align: serverWidget.LayoutJustification.LEFT
            });
            portlet.addColumn({
                id: 'amountremaining', label: 'Open Amount',
                type: serverWidget.FieldType.TEXT, align: serverWidget.LayoutJustification.RIGHT
            });
        }
        // Edit/View link to the left of the Number column, built from the internalid value of each row.
        portlet.addEditColumn({
            column: 'tranid',
            showView: true,
            link: '/app/accounting/transactions/custinvc.nl',
            linkParam: 'internalid',
            linkParamName: 'id'
        });

        const invoiceSearch = search.create({
            type: search.Type.INVOICE,
            filters: [
                ['mainline', 'is', 'T'], 'AND',
                ['status', 'anyof', 'CustInvc:A']          // Open. Check the status code in your account.
            ],
            columns: [
                search.createColumn({ name: 'trandate', sort: search.Sort.ASC }),
                'internalid', 'tranid', 'entity', 'duedate', 'amountremaining'
            ]
        });

        let remaining = isCenter ? ROWS_CENTER : ROWS_SIDE;
        invoiceSearch.run().each((result) => {
            portlet.addRow({
                row: {
                    internalid: result.getValue('internalid'),
                    tranid: result.getValue('tranid'),
                    entity: result.getText('entity'),
                    duedate: result.getValue('duedate'),
                    amountremaining: result.getValue('amountremaining')
                }
            });
            remaining -= 1;
            return remaining > 0;     // returning false stops the loop
        });
    };

    return { render };
});
