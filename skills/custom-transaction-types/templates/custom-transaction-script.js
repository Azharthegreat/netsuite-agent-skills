/**
 * Create and load an instance of a custom transaction type.
 * Record type id = the type's script id: customtransaction_<id> (Basic, Journal, Header only),
 * customsale_<id> (Sales), custompurchase_<id> (Purchase). Placeholders below.
 *
 * Line fields depend on the style (Oracle: How List Styles Affect Your Integration):
 *   Basic:   account + amount per line; debit and credit are ignored. The balancing side comes
 *            from the type's Account field and Credit box.
 *   Journal: account + debit or credit per line; amount is ignored; lines must balance.
 *   Header only: no Lines sublist; a Custom GL Lines plug-in builds the impact.
 *
 * Creating records writes data: run in a sandbox first and ask the user before production.
 *
 * @NApiVersion 2.1
 * @NScriptType UserEventScript
 */
define(['N/record', 'N/log'], (record, log) => {
    const BASIC_TYPE = 'customtransaction_example_accrual';   // Basic style
    const JOURNAL_TYPE = 'customtransaction_example_journal'; // Journal style

    /** Basic style: one line per account with an amount. The type's Account field balances it. */
    const createBasicExample = (subsidiaryId, lineAccountId, amount) => {
        const tran = record.create({ type: BASIC_TYPE, isDynamic: true });
        tran.setValue({ fieldId: 'subsidiary', value: subsidiaryId });   // OneWorld only

        tran.selectNewLine({ sublistId: 'line' });
        tran.setCurrentSublistValue({ sublistId: 'line', fieldId: 'account', value: lineAccountId });
        tran.setCurrentSublistValue({ sublistId: 'line', fieldId: 'amount', value: amount });
        tran.setCurrentSublistValue({ sublistId: 'line', fieldId: 'memo', value: 'Example line' });
        tran.commitLine({ sublistId: 'line' });

        return tran.save();
    };

    /** Journal style: a balanced debit line and credit line, as in Oracle's Custom Transaction sample. */
    const createJournalExample = (subsidiaryId, debitAccountId, creditAccountId, amount) => {
        const tran = record.create({ type: JOURNAL_TYPE, isDynamic: true });
        tran.setValue({ fieldId: 'subsidiary', value: subsidiaryId });   // OneWorld only

        tran.selectNewLine({ sublistId: 'line' });
        tran.setCurrentSublistValue({ sublistId: 'line', fieldId: 'account', value: debitAccountId });
        tran.setCurrentSublistValue({ sublistId: 'line', fieldId: 'debit', value: amount });
        tran.setCurrentSublistValue({ sublistId: 'line', fieldId: 'memo', value: 'Example debit' });
        tran.commitLine({ sublistId: 'line' });

        tran.selectNewLine({ sublistId: 'line' });
        tran.setCurrentSublistValue({ sublistId: 'line', fieldId: 'account', value: creditAccountId });
        tran.setCurrentSublistValue({ sublistId: 'line', fieldId: 'credit', value: amount });
        tran.setCurrentSublistValue({ sublistId: 'line', fieldId: 'memo', value: 'Example credit' });
        tran.commitLine({ sublistId: 'line' });

        return tran.save();
    };

    /** The status code (A to Z) lives in transtatus. Compare to the Code shown on the Statuses subtab. */
    const beforeSubmit = (ctx) => {
        const status = ctx.newRecord.getValue({ fieldId: 'transtatus' });
        log.debug({ title: 'transtatus', details: status });
    };

    // The create helpers are examples to copy into the script that needs them (a Suitelet,
    // Map/Reduce or another entry point); only beforeSubmit is an entry point here.
    return { beforeSubmit };
});
