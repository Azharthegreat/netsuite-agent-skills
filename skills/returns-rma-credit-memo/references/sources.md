# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_N1303799.html : Customer Returns Process (six steps)
- section_N1310133.html : Customer Return Authorization Status (both status tables)
- section_N1305008.html : Preferences for Customer Returns (Default Return Authorization Status, Refund in Advance of Return, Restock or Write-off, Minimum Return Quantity)
- section_N1388149.html : Order Management Accounting Preferences (Returns section: Default Return Auth. Status, Refund in Advance of Return, Restock Returned Items, Write-Off Account for Returns)
- section_N1307628.html : Receiving a Customer Return (Receive Returned Order, Restock, Save & Refund, Advanced Receiving)
- section_N1313511.html : Refunding an Authorized Customer Return (Refund Returns, Credit/Refund column, deletion rule)
- section_N1310987.html : Customer Credits and Refunds (credit memo vs customer refund vs cash refund)
- section_N1311510.html : Issuing a Customer Credit Memo
- section_N1312521.html : Applying a Customer Credit Memo (three routes, same A/R account and currency)
- section_N1313840.html : Refunding an Open Balance (Issue Customer Refund steps)
- section_N1460914.html : Customer Transaction GL Impact

## Not verified

- Letters in `transaction.status` for return authorizations. Use BUILTIN.DF.
- Whether the status changes from Pending Refund to Refunded when a credit memo is created but not yet refunded in cash, for credit-type RMAs. Oracle's status table says "credit memo or cash refund".
- The approval step on the RMA (button or list). Oracle's returns overview calls it "Approve the RMA" and links to another page that was not read.
- GL posting of credit memos and customer refunds: Oracle's page shows Sales Income debits for both, which looks simplified. Check GL Impact on the record.
- Exact name of the write-off account preference, read from the Order Management summary only.
- Behaviour of the Save & Refund button beyond "go to the cash refund for this return".
