# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_N1288824.html : Applying a Payment on the Customer Payment Page (Apply subtab, Auto Apply, Credits and Deposits subtabs, Discount Taken, overpayment, Account vs Undep. Funds)
- section_N1294497.html : Managing Undeposited Customer Payments
- section_N1542431.html : Making Deposits (Payments, Other Deposits, Cash Back subtabs, edit rules, permissions)
- section_N1312521.html : Applying a Customer Credit Memo (same A/R account and currency rule, Auto Apply behaviour)
- section_N1460914.html : Customer Transaction GL Impact (customer payment debit Undeposited Funds, credit Accounts Receivable)
- section_4702990460.html : Recording Tax on Prompt Payment Discount (Amount After Discount on the invoice Billing subtab, terms such as 2% 10 Net 30). Read through a search summary, not opened in full.
- section_N1299826.html : Applying a Customer Deposit

Third party (labelled as such):

- Public vendor guides listing CustInvc status letters (A Open, B Paid In Full). Verify in your account with BUILTIN.DF, as `templates/open-items.sql` query 3 does.

## Not verified

- Whether an overpayment becomes a Customer Deposit or stays unapplied on the payment. Oracle's page says a deposit is created. Community threads describe unapplied payments. The skill tells the user to test.
- SuiteQL columns `foreignamountunpaid`, `foreignpaymentamountused`, `foreignpaymentamountunused`. Confirm in the Records Catalog.
- Discount behaviour when the payment date changes (Oracle Community report only).
- Realized gain or loss posting on foreign currency payments.
- Customer Payment status values and letters. Use BUILTIN.DF.
- The Customer Payments UI topic (section_N1285644.html) was not read. The Customer Payment record page said payments cannot be created through SuiteScript, which conflicts with common practice. The skill makes no scripting claim.
