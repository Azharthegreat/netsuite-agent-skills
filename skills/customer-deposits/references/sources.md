# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_N1296349.html : Customer Deposits (liability, A/R feature, Customer Deposit Balance, consolidated payments, refunds)
- section_N1296669.html : Recording a Customer Deposit (menu path, Account vs Undep. Funds, Create Deposit from sales order, statuses)
- section_N1299826.html : Applying a Customer Deposit (Deposit Application, two routes, Applied To subtab)
- section_N1300211.html : Issue Refunds for Customer Deposits (Issue Customer Refund, deposit application created, edit rule)
- section_N1288824.html : Applying a Payment on the Customer Payment Page (Deposits subtab, sales order deposit usable only when Billed, Canceled or Closed, Auto Apply does not apply deposits)
- section_N1312521.html : Applying a Customer Credit Memo (Auto Apply behaviour)
- section_N1460914.html : Customer Transaction GL Impact (customer deposit debit and credit example)
- section_157141180023.html : Track Customer Deposit Balances (custom fields, saved search, scripts)
- section_N1542431.html : Making Deposits (Undeposited Funds list)

Third party (labelled as such):

- An accounting firm blog post on refunding a customer deposit, for the application and refund entries. Marked unconfirmed in the skill.
- An integration vendor's note that a payment method and a deposit on one order are rejected. Marked as a vendor note.

## Not verified

- The Fully Applied status on customer deposits. Oracle's Recording a Customer Deposit page names only Unapproved payment, Not deposited and Deposited. Oracle Community threads show Fully Applied on deposits with nothing left to apply.

- GL posting of the Deposit Application and of a refund that refunds a deposit.
- SuiteQL type codes `CustDep`, `DepAppl`, `CustRfnd` and the amount columns (the Oracle use case page uses record type names, not SuiteQL codes).
- Whether the sales order shows deposits natively in your account's form.
- Customer Deposit permission level needed for each action (the Making Deposits page names the permission, not the levels).
- The Oracle "Setting Up Customer Deposits" page that came up in search belongs to an integration connector and was not used.
- Menu path variants: Oracle pages show both "Customers > Accounts Receivable" and "Transactions > Customers". Use global search if one is missing.
