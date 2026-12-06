# Test case table

Fill the first seven columns before any change. Fill Result and Evidence after the deploy. Keep
the table in the ticket, not only in chat.

Change: <one line>
Account tested: <sandbox account, placeholder TSTDRV1234567_SB1>
Role used: <role name>
Tester and date: <name, date>
Baseline run (before change): <date and result of rows marked Bug>

| ID | Type | Precondition and test data | Steps | Expected | Evidence to capture | Result | Evidence link |
|---|---|---|---|---|---|---|---|
| TC-01 | Bug | Test customer A, item X (tax code T1), cart with 1 unit | Log in, add item, open cart | Tax equals 8.00 for the item | Cart screenshot with URL and time; order total field | | |
| TC-02 | Fix | Same as TC-01 with quantity 3 | Change quantity in cart | Tax scales to 24.00 | Screenshot | | |
| TC-03 | Regression | Item Y (tax code T2) | Add to cart | Tax unchanged from before the change (record value from baseline) | Screenshot, baseline value | | |
| TC-04 | Regression | Item Z with zero tax | Add to cart | No tax line | Screenshot | | |
| TC-05 | Edge | Customer with foreign currency | Add item X | Tax in customer currency, rounds correctly | Screenshot, record values | | |
| TC-06 | Role | Sales rep role in the back office | Open the created sales order | Same tax as storefront | Record ID, field values | | |
| TC-07 | Negative | Item with no tax code | Add to cart | No error, no tax | Screenshot, console clean | | |
| TC-08 | Data | Cart with 30 lines | Open cart and checkout | No timeout, no governance error | Execution log screenshot | | |
| TC-09 | Persistence | Reload page and log out and in | Open cart again | Same result | Screenshot | | |

Type values: Bug (the original report), Fix (new correct behaviour), Regression (must not
change), Edge, Role, Negative, Data, Persistence. Add Integration or Email rows when they apply.

## Result values
- PASS: matches Expected, evidence attached.
- FAIL: does not match, evidence attached, linked to the next hypothesis.
- Not verified: not run, with the reason.

## Completeness check before the change
- [ ] The original bug has a row and was run on the target before the change (Result recorded as FAIL).
- [ ] At least one regression row for each thing the change could touch.
- [ ] Each role that uses the feature has a row.
- [ ] Empty, maximum and special-character inputs where inputs exist.
- [ ] A row for each place the same code runs (other record types, other subsidiaries, other
      sites, mobile layout).
- [ ] Evidence is defined per row so a second person can repeat it.

## Summary line (for the status report)
<n> rows: <p> PASS, <f> FAIL, <v> Not verified.
