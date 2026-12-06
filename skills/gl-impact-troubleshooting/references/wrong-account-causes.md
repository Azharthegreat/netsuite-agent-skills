# Where a posting account comes from

Use this to find the record that owns each account on the GL Impact page. Item account fields are from Oracle's "Account Fields on Item Records". Rows marked "verify" are widely known NetSuite behaviour that the pages used here did not state in one place.

| GL line | Usual source | What to check |
|---|---|---|
| Sales income | Item Income Account | Item types that carry it: Assembly, Download, Gift Certificate, Inventory, Kit/Package, Non-inventory for sale or resale, Other Charge for sale or resale, Service for sale or resale |
| COGS | Item COGS Account | Inventory and Assembly items only. Required on those items |
| Inventory asset | Item Asset Account | Inventory and Assembly items only |
| Accounts receivable, accounts payable | The Account field on the transaction header (verify) | Forms can default it. Changing the form can change it. Multiple A/R accounts are common |
| Expense on a bill | Expense Account on non-inventory, other charge and service items for purchase or resale, or the account typed on an expense line | Check which subtab the line is on |
| Discount, markup, payment items | The item's Account field | Discount and Markup items can be Non-posting |
| Undeposited funds or bank | Customer payment and deposit forms, "Group with Undeposited Funds" on payment items | Check the payment method and item |
| Variance lines | Price Variance, Quantity Variance, Exchange Rate Variance, Customer Return Variance, Vendor Return Variance, Purchase Price Variance accounts on the item | Appear only for the right transaction types and costing methods |
| Deferred revenue | Deferred Revenue Account on the item | Needs Revenue Recognition or Advanced Revenue Management |
| Intercompany deferred revenue | Intercompany Deferred Revenue Account | The account must have Eliminate Intercompany Transactions checked |
| Gain/loss on transfer | Gain/Loss Account | Must differ from the item's COGS and asset accounts |
| Tax | The tax type's Payables Account (sales) or Receivables Account (purchase) in SuiteTax. Legacy tax: the sales and purchase tax accounts on the tax code | See `suitetax-setup` |
| Extra lines you did not expect | A Custom GL Lines plug-in implementation | Custom Script column on GL Impact |

## Why history disagrees with today's setup
- Changing an item's COGS or Asset account does not update existing transactions by default. An item-level checkbox, "Update COGS and Asset accounts on existing transactions when accounts are changed", and the preference "Do Not Update COGS and Asset Accounts on Existing Transactions When Accounts Are Changed" (Setup > Accounting > Accounting Preferences > Items/Transactions > Accounts) control it. Oracle also warns that changing an account on an item after transactions exist can cause problems and says to contact your NetSuite account representative for that.
- Posting period is set from the transaction date, but a locked period can push the suggestion to the next open one, and transactions under approval get their period at approval.
- A voided transaction with custom lines is handled like one with standard lines.

## Questions that narrow it fast
1. Which book is the wrong line in?
2. Is the line standard or custom (Custom Script column)?
3. Was the item or header account changed after the transaction date?
4. Is the period open, locked or closed, and was approval involved?
5. Which role saved it, and did a script or import set the account?
