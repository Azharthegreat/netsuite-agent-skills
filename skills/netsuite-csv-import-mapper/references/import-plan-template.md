# Import plan (fill in, then share with the user)

| Item | Decision |
|---|---|
| Record type | |
| Import type | Add / Update / Add or Update |
| Why that type | |
| Key column | Internal ID / External ID / other, and where it comes from |
| One row per | record / line |
| Group column (if lines) | |
| Body fields on first row | |
| Date format (importing user's preference) | |
| Decimal delimiter, column delimiter | |
| Multi-select delimiter | |
| Server scripts and workflows | On / Off, with the reason and who agreed |
| Overwrite Missing Fields / Overwrite Sublists | |
| Custom form | |
| Total rows, total records | |
| Files (limit 25,000 records, 50 MB each) | |
| Sandbox test rows | row numbers or ids |
| Sandbox result | |
| Production go | yes from: name and date |
| Rollback | how to find the created records (external id prefix, created date) and how to undo them |

Rollback tip: give every created record an external id with a unique prefix for this run, so a saved
search or SuiteQL query can list exactly what the job created.
