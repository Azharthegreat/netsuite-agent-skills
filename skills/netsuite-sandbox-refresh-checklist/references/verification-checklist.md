# Post-refresh verification table

Copy this table into the ticket. Fill Result with PASS, FAIL or Not verified. Evidence is a
screenshot name, a record ID, a log line or an email header, never "looked fine".

| # | Check | How | Result | Evidence |
|---|---|---|---|---|
| 1 | Email routing value is what production set | Setup > Company > Email > Email Preferences, Email Options subtab (in the sandbox) | | |
| 2 | A test email goes to the test address, not to the real recipient | Trigger one email from a test record owned by a test contact; read the received message | | |
| 3 | Web store emails (order confirmation) go to the test address | Place a test order as a test customer | | |
| 4 | No scheduled script is running unexpectedly | Customization > Scripting > Script Deployments, filter on status; also read the Execution Log of each scheduled script for runs since activation (menu names can differ by account, verify in yours) | | |
| 5 | Scheduled SuiteScripts and Map/Reduce deployments are in the expected state | Same list; compare with the pre-refresh inventory | | |
| 6 | Script parameters and custom records with URLs or keys point to test targets | Search the inventory from the pre-refresh list | | |
| 7 | Outbound webhooks and SFTP targets are test endpoints | Read the settings, then trigger one event and read the receiver's log | | |
| 8 | Integration records present and Enabled | Setup > Integration > Manage Integrations | | |
| 9 | New TBA tokens created, external system updated, one successful call | Setup > Users/Roles > Access Tokens, then the external system's log | | |
| 10 | OAuth 2.0 apps re-authorized | Setup > Users/Roles > OAuth 2.0 Authorized Applications; one API call | | |
| 11 | M2M mapping recreated, token request succeeds, `kid` updated in the client | `scripts/check_jwt_claims.py` from `netsuite-oauth2-m2m-setup`, then one token request | | |
| 12 | Payment processing profiles re-authenticated, in test mode, test card works | Setup > Accounting > Payment Processing Profiles; one test transaction with a test card | | |
| 13 | Web store domain set up and loads | Open the domain in a browser, not the cached tab | | |
| 14 | Test customer can log in to the storefront and has the expected role | Log in as the test customer; open My Account; check Customer Center role assignment | | |
| 15 | Hard-coded links in content point to the sandbox (or use tags) | Open the home page, a category, the cart, and a content page and read the link targets | | |
| 16 | SAML or SSO works (if used) | One login through the identity provider test tenant | | |
| 17 | Access After Sandbox Refresh is the intended value | Setup > Company > Sandbox Accounts | | |
| 18 | Sandbox-only customizations redeployed and pass their own test cases | SDF deploy (with approval), then run the change's test table | | |
| 19 | File Cabinet sample: three files you rely on exist and match production | Open them, compare size and modified date | | |
| 20 | Count check: users, items, customers within expected range of production | Saved search counts in both accounts | | |

## Rules for this table
- A row you did not run is "Not verified". Do not infer PASS from a neighbouring row.
- Evidence never includes real customer data. Mask names and emails in screenshots.
- If row 1 or 2 fails, stop. Fix email routing before any other step that can send mail.
- Close the ticket with the count of PASS, FAIL and Not verified.
