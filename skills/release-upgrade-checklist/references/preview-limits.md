# Release Preview: what is and is not there

From Oracle's "Features Available for Testing in Release Preview", "Overview of Release Preview",
"Accessing Your Release Preview Account" and "Preparing for Testing" pages (the versions read
describe NetSuite 2026.2). Re-read the page for the release you are testing.

## Account facts
| Item | Oracle statement |
|---|---|
| Purpose | Verify your existing business workflows. Testing new features is not expected. |
| Request | Administrator, Setup > Company > Release Preview, Request Release Preview, in production or a sandbox |
| Creation time | About 5 to 7 calendar days, varies with size, integrations and demand |
| Data | A backup of the source account as of the Snapshot Date, including customizations and user passwords |
| Login | Same URL as production. Role list shows Release Preview in the Account Type column. Release Preview Login icon in What's new in the Suite portlet |
| Initial access | Administrators only. Others: employee record, Access subtab, Give Access, or CSV import of Give Access |
| Lifetime | Until the source account upgrades, or 14 consecutive days without login (purged) |
| Isolation | Nothing done in Preview reaches production |
| Notifications | Administrator emails: ready, Release Preview reminder, upgrade reminder |

## Not copied or changed
| Feature | In Preview |
|---|---|
| TBA tokens | Not copied. Create new tokens in Preview. |
| OAuth 2.0 authorizations | Not copied (Oracle's "Managing OAuth 2.0 Authorized Applications"). Re-authorize in Preview. |
| SAML SSO | Configuration not copied. Configure again. |
| Web store domains | Not copied. Create new unique domains. |
| Credit card numbers | Replaced by test numbers. Test mode on payment profiles. |
| SSN or TIN | Not copied. Use test values. |
| Scheduled scripts | Copied, not scheduled, run manually. Scheduled testing only in a sandbox. |
| Scheduled workflows | Not run automatically, test manually. |
| Saved searches (email notifications and outgoing email) | Set inactive. Email routing follows the Release Preview email company preference. |
| Scheduled reports | Do not send email. Alert Me When Ready reports do. |
| Email campaigns | Fewer than 25 recipients. |
| Scheduled saved searches and email alerts | Behave as in production. Whether mail is sent, and to whom, depends on the Release Preview email company preference (sent to a specific user or not at all). |
| Memorized transactions | Start only after a user first logs in to Preview. |
| NetSuite Connector | One connector account cannot connect to production, sandbox and Preview together. |
| SuiteAnalytics Connect | Host name contains "rp". |
| SOAP web services | Requests and responses accessible for one day. |
| Two-factor authentication | Settings shared with production. No re-enrollment. |
| Managed bundle upgrades | Not pushed to Preview. Install manually. |
| Not available | Fax, Intelligent Recommendations, NetSuite Analytics Warehouse, Outlook Integration, Payroll |

"No actions taken" in Oracle's table means the feature is available but no email is sent, no
campaign runs and no payment is processed.

## Setup order inside Preview
1. Log in as an Administrator, grant access to testers.
2. Re-create TBA tokens or OAuth 2.0 authorizations and give them to the external systems' test
   tenants.
3. Configure SAML if testers use it.
4. Set up web store domains.
5. Re-enter payment profile credentials where needed, use test card numbers.
6. Run scheduled scripts and workflows by hand when a test needs them.
7. Only then start the test rows.
