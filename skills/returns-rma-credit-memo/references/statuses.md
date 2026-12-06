# Return authorization statuses

From Oracle's "Customer Return Authorization Status". The list is at Transactions > Customers > Issue Return Authorizations > List. Which table applies depends on whether the Return Authorizations and Advanced Receiving features are on.

## Advanced Receiving on

| Status | Meaning |
|---|---|
| Pending Approval | Not yet authorized |
| Pending Receipt | Authorized, waiting for items |
| Partially Received | Not all items received |
| Pending Refund | All items received, credit memo or cash refund still pending (includes partially refunded returns) |
| Refunded | Completely received and refunded |
| Canceled | Canceled |
| Closed | All lines closed |

## Advanced Receiving off

| Status | Meaning |
|---|---|
| Pending Approval | Not yet authorized |
| Pending Refund | Approved, waiting for receipt and refund |
| Partially Refunded | Partially received and refunded |
| Refunded | Completely received and refunded |
| Canceled | Canceled |
| Closed | All lines closed |

Integration vendors sometimes print "Cancelled" and a combined "Pending Refund/Partially Received". Oracle's page uses "Canceled" and does not list the combined value. If the account returns it, treat the account as the source.

## SuiteQL

Status values are single letters on the `transaction` table with `type = 'RtnAuth'`. Letters were not confirmed from a source read for this skill. Select `BUILTIN.DF(t.status)` and group on it.

```sql
SELECT t.status, BUILTIN.DF(t.status) AS status_label, COUNT(*) AS n
FROM transaction t
WHERE t.type = 'RtnAuth'
GROUP BY t.status, BUILTIN.DF(t.status)
ORDER BY n DESC;
```

## Stuck-status checks

| Status | Check |
|---|---|
| Pending Approval | Default Return Auth. Status preference. Approver permission. Approve at the RMA record (Approve button) or list. Verify the approval path in your account. |
| Pending Receipt | No item receipt yet. Click Receive on the RMA, or use Receive Returned Order. |
| Partially Received | Remaining lines not received. Receive them or close the lines. |
| Pending Refund | Credit memo or cash refund missing, or only partly created. Use Refund Returns. Check Refund in Advance of Return if the RMA is missing from the list. |
| Refunded but money not returned | A credit memo is not money. Apply it or issue a customer refund. See credit-memo-and-refund.md. |
