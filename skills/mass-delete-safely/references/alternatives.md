# Reversible alternatives to deleting

| Goal | Use | What it does | Reverse with |
|---|---|---|---|
| Stop a record being used | Inactive checkbox | Record stays. It no longer appears on transactions or in selection lists | Clear Inactive |
| Stop a customer being used, many at once | Lists > Relationships > Customers, check Show Inactives, tick the Inactive column, Submit | Same, for many rows | Same steps, clear the boxes |
| Stop an account being used | Inactive. Move the balance to another account first | Hidden unless Show Inactives | Clear Inactive |
| Cancel a posted transaction | Void | Total and lines become 0, record and audit trail kept. Voiding a transaction that closed another reopens that one | Not undone by the Void action itself. A voided transaction cannot take GL-impacting changes, including the posting period (Oracle). Check the account's rules before relying on an unvoid |
| Cancel the unfulfilled part of an order | Close lines or Close | Keeps the original quantity | Clear the Closed box on all lines to reopen |
| Remove clutter from lists | Inactive then filter on Inactive = No in searches | Hides without removing | Clear Inactive |
| Fix duplicates | Merge (see `netsuite-duplicate-detection`) | Keeps one record and its transactions | Merges cannot be reversed (customers) |

## Cautions
- Inactive records still appear in searches where the Inactive filter is Either or Yes, and can be added to transactions from those searches (Oracle). Set Inactive = No in the criteria to exclude them.
- Inactivating or activating accounts may limit subsidiary access for users with custom roles (Oracle).
- Several record types have an Inactivate mass update: Cases, Files, Companies, Contacts, Customers, Vendors, Partners, Campaign, Email, Fax and System Email templates (Oracle's Available Mass Updates page).
