# Payment application mismatch causes

Each row: symptom, likely cause, what to open to prove it. Rows marked (verify) rest on Oracle Community reports or are not described on the Oracle pages read.

## Invoice still open

| Symptom | Cause | Proof |
|---|---|---|
| Payment saved, invoice Amount Due unchanged | Nothing ticked on the Apply subtab, payment left unapplied | Payment: Unapplied amount, Apply subtab |
| Invoice not listed on the Apply subtab | A/R Account differs from the payment's. Invoice in another currency than the payment | Invoice A/R account and currency vs payment header |
| Small balance remains | Discount was not entered in Discount Taken, or an early payment discount lapsed | Invoice Billing subtab Amount After Discount, payment Discount Taken column |
| Customer paid the sub-customer's invoice | Payment recorded on the parent without Consolidated Payments | Customer hierarchy, payment Customer field |
| Payment applied to an old invoice instead of the intended one | Auto Apply picks the oldest outstanding invoices | Payment Apply subtab |
| Payment deleted or edited later | Invoice reopened | System Notes on the invoice and payment |

## Credits and deposits do not apply

| Symptom | Cause |
|---|---|
| Credit memo exists but is not used | Auto Apply on a payment does not apply credits or deposits. Tick them on the Credits or Deposits subtab |
| Credit memo not listed | A/R account or currency differs from the invoice |
| Deposit not available | Unapplied part of a sales-order deposit usable only when that order is Billed, Canceled or Closed. A sales-order deposit is also reserved for that order's invoice |
| Credit memo already applied when created from an invoice | A credit memo created with the Credit button on an invoice is applied to that invoice automatically (Oracle Community report, verify) |

## Overpayment

Oracle's page says a payment larger than the amount owed creates a customer deposit for the remainder. Community threads describe overpayments left as unapplied on the payment. Check which one happened:

1. Payment Apply subtab: Unapplied amount.
2. Customer record, Transactions: is there a Customer Deposit with the same date and amount?
3. Customer record Financial subtab: Customer Deposit Balance.

Then either apply the remainder to a later invoice (payment Deposits subtab or the deposit's Apply button) or refund it (`customer-deposits`, `returns-rma-credit-memo`).

## Undeposited Funds and deposits

| Symptom | Cause | Proof |
|---|---|---|
| Payment missing from Make Deposits | Payment posted to a bank account (Account), not Undep. Funds | Payment Account field |
| Bank shows double the cash | Payment posted to the bank account and also deposited | Payment account, Deposit record lines |
| Undeposited Funds balance never reaches zero | Payments not yet on a deposit, or other items posted to Undeposited Funds (customer deposits, cash sales, cash refunds, journal entries can also post there) | Account register for Undeposited Funds |
| Deposit Amount cell blank | Payment currency differs from the bank account currency | Enter the amount manually |
| Cannot edit a payment on a deposit | The payment sits on a Deposit record | Related records of the payment |
| Deposit total differs from the statement | Deposit amount edited after reconciliation, cash back entered, other deposits added | Deposit record subtabs, reconciliation history |
| Deposit cannot be saved | A payment on the Payments subtab was deleted by another user meanwhile | Re-open Make Deposits |

## Foreign currency

- Payment in a currency other than the invoice's cannot be applied directly (the Apply subtab filters by currency). Select the currency on the payment header.
- Exchange rate differences between invoice and payment post to a realized gain or loss. How they post is not covered by the pages read. Verify in your account and ask the accounting owner.
