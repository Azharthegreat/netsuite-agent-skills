# 3 Way Match Vendor Bill Approval workflow

Part of the NetSuite Approvals Workflow SuiteApp (Bundle ID 537941). The SuiteApp holds three workflows: Vendor Bill Approval, 3 Way Match Vendor Bill Approval and Invoice Approval. Accounts with the older Vendor Bill Approval SuiteApp are upgraded automatically. It does not support other languages. For Multi-Language use the SuiteApprovals SuiteApp.

## Prerequisites (set before installing)

| Where | Setting |
|---|---|
| Setup > Company > Enable Features, Accounting subtab | A/P |
| Transactions subtab | Purchase Orders, Advanced Receiving |
| Employees subtab | Approval Routing |
| SuiteCloud subtab | SuiteFlow |
| Setup > Accounting > Accounting Preferences, Approval Routing subtab | Vendor Bills |

Install adds the workflow and 23 saved searches that run the exception criteria. Roles given access automatically: CEO, CFO, Accountant, Accountant (Reviewer), Bookkeeper, Warehouse Manager, A/P Clerk. For a supervisor to approve, grant Edit on Transactions: Vendor Bill Approval and Bills. Each bill creator needs a supervisor, who becomes the approver.

Release: Customization > Scripting > Workflows, open 3 Way Match Vendor Bill Approval, pencil icon, Change Status. Default status is Not Running.

## Tolerance and difference fields

| Field | Where set |
|---|---|
| Vendor Bill - Purchase Order Quantity Tolerance | Item, vendor (Financial subtab), subsidiary (Vendor Bill Matching subtab, OneWorld) |
| Vendor Bill - Purchase Order Amount Tolerance | Same |
| Vendor Bill - Purchase Order Quantity Difference | Same |
| Vendor Bill - Item Receipt Quantity Tolerance | Same |
| Vendor Bill - Item Receipt Amount Tolerance | Same |
| Vendor Bill - Item Receipt Quantity Difference | Same |

Oracle's tolerance-limits page does not say which of these appear on the item record, and does not describe precedence between item, vendor and subsidiary values. Test it in sandbox.

## Exception criteria (23 saved searches)

| State | Criteria |
|---|---|
| Bill Validation | VB-PO: Terms, Receipt of Item, VB-PO: Location, VB Standalone |
| Quantity Tolerance Validation | VB-PO and VB-IR, each against Vendor, Item and Subsidiary quantity tolerance |
| Quantity Difference Validation | VB-PO and VB-IR, each against Vendor, Item and Subsidiary quantity difference. Plus VB Qty Greater Than PO Qty, VB Qty Less Than PO Qty |
| Amount Validation | VB-PO Vendor, Item and Subsidiary amount tolerance. Plus VB Amt Greater Than PO Amt, VB Amt Less Than PO Amt |

All have the prefix [SS] in the workflow.

## Disabling conflicting criteria

Oracle: copy the workflow, disable conflicting exceptions in the copy, run it after saving.

- Using tolerance limits: disable VB Qty Greater Than PO Qty, VB Qty Less Than PO Qty, VB Amt Greater Than PO Amt, VB Amt Less Than PO Amt.
- Using difference limits: disable VB Qty Greater Than PO Qty and VB Qty Less Than PO Qty.
- Oracle's example: difference limits of 4 on a vendor, PO for 100, 98 received, bill for 98. The enabled VB Qty Less Than PO Qty criterion still routes the bill, even though the gap is inside the limit.
- Before running a custom copy, set the original workflow's release status to Not Running.

## States and statuses

Approval Routing check (supervisor present, Vendor Bills preference on), Bill Validation (status Pending Approval, supervisor assigned), Quantity Tolerance Validation, Quantity Difference Validation, Amount Validation (exceptions found: Pending Approval, none: Approved), Pending Approval (Bill Exception button shows exceptions, record locked, supervisor emailed), Rejected (creator emailed, can resubmit or cancel), Approved (creator emailed).

## Limits and notes
- Partially received item receipts are not supported.
- Bill in Advance of Receipt on with a receipt attached: receipt checks are skipped. No receipt attached: the bill is still checked.
- The workflow is a template and can be modified.
- Blank vendor and subsidiary limit fields mean criteria using them do not run.

## Mismatch causes to check

| Cause | Where to look |
|---|---|
| Bill entered without a PO | VB Standalone exception |
| Terms or location differ from PO | Bill Validation exceptions |
| No receipt yet | Receipt of Item exception, or Bill in Advance of Receipt preference |
| Bill not linked to the receipt it relates to | Receipts column on the bill (Match Bill to Receipt) |
| Different exchange rate on receipt and bill | Variance journal, exchange rate variance |
| Item without variance accounts | Item record variance account fields |
| Drop ship line with Match Bill to Receipt ticked | PO line |
| PO line left open | Close it or finish receiving and billing before posting by PO lines |
| Posting period closed or A/P locked | Post Vendor Bill Variances period and lock settings |
