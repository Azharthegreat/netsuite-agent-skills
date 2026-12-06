/**
 * Custom GL Lines plug-in implementation (SuiteScript 2.x).
 *
 * Adds a balanced pair of lines for a fee held in a body field. Placeholders
 * below are examples: replace the ids with your own and get them confirmed by
 * the accountant. Oracle's own 2.x sample uses @NApiVersion 2.x and the script
 * type customglplugin. Whether 2.1 works for this script type: verify in your account.
 *
 * @NApiVersion 2.x
 * @NScriptType customglplugin
 */
define([], function () {
    // Placeholders. Internal ids of accounts, not names.
    var FEE_EXPENSE_ACCOUNT_ID = 123;
    var FEE_FIELD_ID = 'custbody_example_fee';

    function customizeGlImpact(context) {
        var rec = context.transactionRecord;     // read-only
        var standardLines = context.standardLines;
        var customLines = context.customLines;
        var bookId = context.book.id;

        var rawFee = rec.getValue({ fieldId: FEE_FIELD_ID });
        var fee = Number(rawFee);
        if (!fee || fee <= 0) {
            return; // nothing to add, and no lines means the transaction still balances
        }
        if (standardLines.count < 1) {
            return;
        }

        // Line 0 is the summary line. Use its account as the other side of the fee.
        var mainAccountId = standardLines.getLine({ index: 0 }).accountId;
        if (!mainAccountId) {
            return;
        }

        var amount = fee.toFixed(2); // amounts are strings, rounded to currency precision
        var memo = 'Fee (book ' + bookId + ')';

        var debitLine = customLines.addNewLine();
        debitLine.accountId = FEE_EXPENSE_ACCOUNT_ID;
        debitLine.debitAmount = amount;
        debitLine.memo = memo;
        debitLine.isBookSpecific = false; // copy to secondary books

        var creditLine = customLines.addNewLine();
        creditLine.accountId = mainAccountId;
        creditLine.creditAmount = amount; // must be a positive value
        creditLine.memo = memo;
        creditLine.isBookSpecific = false;
    }

    return {
        customizeGlImpact: customizeGlImpact
    };
});
