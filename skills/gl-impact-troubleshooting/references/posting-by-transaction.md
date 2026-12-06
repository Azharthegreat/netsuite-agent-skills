# Posting and non-posting transactions

From Oracle's Sales, Customer and Vendor/Purchase "GL Impact" topics. Journal lines are Oracle's own examples, not rules for every account setup. "Verify in your account" applies to any exact account name.

| Transaction | Posts? | Oracle's example lines |
|---|---|---|
| Sales order | No | None. "They don't post an amount to your ledger accounts" |
| Return authorization | No | None until items are received back |
| Purchase order | No | None |
| Item fulfillment | Yes | Debit Cost of Goods Sold, credit Inventory Asset, at your cost for the item |
| Invoice | Yes | Debit Accounts Receivable, credit Sales Income |
| Cash sale | Yes | Debit Undeposited Funds, credit Sales Income |
| Statement charge | Yes | Debit Accounts Receivable, credit Sales Income |
| Customer payment | Yes | Debit Undeposited Funds, credit Accounts Receivable |
| Customer deposit | Yes | Debit Undeposited Funds, credit Customer Deposits |
| Return receipt | Yes | Debit Inventory Asset, credit Cost of Goods Sold |
| Credit memo | Yes | Debit Sales Income, credit Accounts Receivable |
| Refund | Yes | Debit Sales Income, credit Checking (or Undeposited Funds for cash refunds) |
| Item receipt | Yes | Debit Inventory Asset, credit Accrued Purchase |
| Vendor bill | Yes | Debit Accrued Purchase, credit Accounts Payable |
| Vendor payment | Yes | Debit Accounts Payable, credit Checking |
| Vendor credit | Yes | Debit Accounts Payable, credit Inventory Asset |

Notes
- Oracle's COGS page says average costing is the default and that item cost is set when the item is received, by purchase or inventory adjustment.
- Advanced Receiving lets item receipts post to other accounts.
- Oracle's COGS page lists Accounts Payable as increasing on receipt, while the Vendor/Purchase page shows Accrued Purchase. The pages are written at different levels of detail. Read the real GL Impact of your own item receipt.
- Non-posting transactions "list debits to the related non-posting registers" on their GL Impact page.
- Custom transaction types: header-only styles rely on a Custom GL Lines plug-in implementation to produce GL impact.
