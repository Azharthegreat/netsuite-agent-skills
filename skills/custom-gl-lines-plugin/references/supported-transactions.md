# Transactions supported by the plug-in

From Oracle's "Transaction Types Supported By Custom GL Lines Plug-in" (44 types, internal type id in brackets).

Assembly Build [assemblybuild], Assembly Unbuild [assemblyunbuild], Bill [vendorbill], Bill Credit [vendorcredit], Bill Payment [vendorpayment], Blanket Purchase Order [blanketpurchaseorder], Book-Specific Journal Entry [journalentry], Cash Refund [cashrefund], Cash Sale [cashsale], Check [check], Credit Card Charge [creditcardcharge], Credit Card Refund [creditcardrefund], Credit Memo [creditmemo], Customer Deposit [customerdeposit], Customer Payment [customerpayment], Customer Refund [customerrefund], Deposit [deposit], Deposit Application [depositapplication], Expense Report [expensereport], Finance Charge [invoice], Inventory Adjustment [inventoryadjustment], Inventory Cost Revaluation [inventorycostrevaluation], Inventory Transfer [inventorytransfer], Inventory Worksheet [inventoryworksheet], Invoice [invoice], Item Fulfillment [itemfulfillment], Item Receipt [itemreceipt], Journal [journalentry], Opportunity [opportunity], Ownership Transfer [ownershiptransfer], Paycheck Journal [paycheckjournal], Purchase Contract [purchasecontract], Purchase Order [purchaseorder], Return Authorization [returnauthorization], Revenue Commitment [revenuecommitment], Revenue Commitment Reversal [revenuecommitmentreversal], Sales Order [salesorder], Store Pickup Fulfillment [storepickupfulfillment], Vendor Prepayment [vendorprepayment], Vendor Return Authorization [vendorreturnauthorization], Work Order [workorder], Work Order Close [workorderclose], Work Order Completion [workordercompletion], Work Order Issue [workorderissue].

## Exceptions
- Finance Charge works only when created through an invoice form and shares the `invoice` id.
- Journal is supported except: voiding and reversing journals, open balance, statistical, intercompany and intercompany elimination journals, revaluation journals, Collect Tegata and Pay Tegata, revenue reclassification and revenue arrangement journals, time posting to journal entry, recognize gift certificate income, allocate paycheck to jobs, payroll funding, YTD process and payroll batch journals, and paycheck journals.
- Book-Specific Journal Entry shares the `journalentry` id. On the transaction record the `accountingbook` field is null for a standard journal and holds the book id for a book-specific one.
- The plug-in does not run on book-specific revenue commitments or book-specific sales orders.

## Behaviour
- Runs once, for the book of the journal entry. If not configured for that book, it does not run.
- Voided transactions with custom lines are handled like voided transactions with standard lines.
- Custom lines take Posting or Non-Posting from the standard lines.
- Due date on custom lines is set to the transaction date on save, so lines show on aging reports.
