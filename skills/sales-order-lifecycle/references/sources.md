# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_N1220604.html : Viewing the Status of Sales Orders (both status lists, Advanced Shipping, Fulfilled and Invoiced columns)
- section_N1218788.html : Approving Sales Orders (Approve Sales Orders path, mass approval, reset to Pending Approval, re-approval preference)
- section_N1388149.html : Order Management Accounting Preferences (Default Sales Order Status, Perform Item Commitment After Transaction Entry, Fulfill Based on Commitment, Invoice in Advance of Fulfillment)
- section_3765928460.html : Committing Orders (Available Qty, Complete Qty, Do Not Commit, Commit Orders permission, auto commit)
- section_N2281482.html : Selling Inventory (default commit, back ordered, Ship Complete, drop ship not committed)
- section_4698204292.html : Closing a Sales Order (Close Order conditions, queues)
- section_N1220357.html : Closing Line Items on Sales Orders
- section_161133765436.html : Reopening a Closed Sales Order
- section_158039627694.html : Examples of Using SuiteQL in the N/query Module (isclosed filter pattern, SALESORD:B, D and E status codes, line quantity multiplied by -1)
- section_N1240951.html : Billing or Invoicing a Sales Order (without Advanced Shipping a single transaction fulfills and bills the order)

Third party (labelled as such in the skill):

- Public vendor guides listing SuiteQL status letters with BUILTIN.DF labels for SalesOrd. Verify in your account.

## Not verified

- Letters for Pending Approval and Canceled in `transaction.status`. Use BUILTIN.DF.
- The exact quantity columns for fulfilled and invoiced quantity (Oracle's example uses `quantityshiprecv` and `quantitycommitted`). Check the SuiteQL Records Catalog.
- Why approved orders sometimes show Pending Billing (Oracle Community thread, no official answer found).
- Whether a SuiteFlow workflow or approval routing is holding an order. Not covered by the pages used.
- Allow Overage on Item Fulfillments behaviour beyond the one-line preference description.
- Recovering billing after a Close Order on an order with unbilled fulfilled quantity.
