# Release upgrade checklist: NetSuite <release, for example 2027.1>

Copy per release. Fill every cell or write "n/a" with a reason. A test row nobody ran is "Not verified".

## 1. Dates and owners
| Item | Value |
|---|---|
| Account (placeholder) | TSTDRV1234567 |
| Production upgrade date (What's new in the Suite portlet) | |
| Release Preview requested on / by | |
| Release Preview ready on | |
| Release Preview access ends (upgrade date, or 14 days without login) | |
| Release owner | |
| Testers | |
| Cutover owner | |

## 2. Before testing
| # | Task | Owner | Done |
|---|---|---|---|
| 1 | Release notes and Sneak Peeks read, triage table in section 3 filled | | |
| 2 | Release Preview requested by an Administrator | | |
| 3 | Testers given access (Give Access on the employee record) | | |
| 4 | Test plan built from Oracle's template, one sheet per workflow | | |
| 5 | Script deployment inventory exported (Customization > Scripting > Script Deployments) | | |
| 6 | Integration inventory with credential type per integration | | |
| 7 | New TBA tokens or OAuth 2.0 authorizations created in Preview and given to test tenants | | |
| 8 | SAML configured in Preview (if used) | | |
| 9 | Web store domain created in Preview (if used) | | |
| 10 | Payment profiles re-entered with test credentials (if used) | | |
| 11 | Third-party SuiteApp providers told the Preview dates | | |
| 12 | Scheduled events in production listed (name, schedule, owner) | | |

## 3. Release note triage
| Release note item | Area | Pile (ends or changes / new / unrelated) | What we use that it touches | Test row # |
|---|---|---|---|---|
| | | | | |

## 4. Test rows
Result: PASS, FAIL or Not verified. Evidence: record id, file name, log line. Never customer data.

| # | Area | What is tested | Steps | Expected (from production) | Result | Evidence | Tester | Date | Defect or case |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Workflow | Sales order to cash | | | | | | | |
| 2 | Workflow | Purchase to pay | | | | | | | |
| 3 | Workflow | Returns and credit memo | | | | | | | |
| 4 | Workflow | Period close reports | | | | | | | |
| 5 | Script | customscript_example_ue on sales order save | | | | | | | |
| 6 | Script | customscript_example_mr run by hand | | | | | | | |
| 7 | Script | customscript_example_restlet called by external system | | | | | | | |
| 8 | SuiteFlow | Approval workflow | | | | | | | |
| 9 | Integration | Inbound orders (credential type: ) | | | | | | | |
| 10 | Integration | Outbound shipment call (credential type: ) | | | | | | | |
| 11 | Integration | Failure path: expired credential is visible to the owner | | | | | | | |
| 12 | Report | Saved search "example open orders", same date range both accounts | | | | | | | |
| 13 | Report | Financial report totals vs production | | | | | | | |
| 14 | Form | Custom transaction form: open, save, defaults, visibility | | | | | | | |
| 15 | PDF | Invoice PDF, compare with production copy | | | | | | | |
| 16 | PDF | Packing slip and statement | | | | | | | |
| 17 | SuiteApp | Critical workflow per installed SuiteApp | | | | | | | |
| 18 | Web store | Browse, cart, checkout with test card on the Preview domain | | | | | | | |
| 19 | Web store | Login, My Account, order history for a test customer | | | | | | | |
| 20 | Access | One login per role family, 2FA and SSO as used | | | | | | | |
| 21 | Analytics | Dashboard KPIs and portlets | | | | | | | |
| 22 | Connect | SuiteAnalytics Connect client against the rp host (if used) | | | | | | | |

## 5. Deprecation watch
| Item | Where we use it | Oracle date or release | Owner | Plan |
|---|---|---|---|---|
| SuiteScript 1.0 scripts | | 2027.1 end-of-life support, 2028.1, 2028.2 | | |
| Scripts on @NApiVersion 2.0 or 2.x | | 2028.2 | | |
| TBA integrations (new ones blocked from 2027.1) | | 2027.1, tentatively 2028.2 | | |
| New OAuth 2.0 authorization code integrations without PKCE (existing ones keep working) | | 2027.1 | | |
| Old Transaction Form PDF or HTML layouts | | future release | | |
| Items from this release's notes | | | | |

Dates are what Oracle's pages said when last read. Re-check each release.

## 6. Defects
| # | Description | Support case | Status | Production impact | Workaround |
|---|---|---|---|---|---|
| | | | | | |

## 7. Cutover
| Step | Owner | Approved by | Done |
|---|---|---|---|
| Users notified (service release notification) | | | |
| Scheduled events disabled before the upgrade (Oracle's guidance, a production change) | | | |
| Upgrade completed (confirm in the account) | | | |
| Scheduled events re-enabled | | | |
| Smoke test in production: login, one order, one integration call, one PDF, one scheduled script run | | | |
| Execution Logs and integration dashboards checked for new errors | | | |

## 8. Close
PASS: __   FAIL: __   Not verified: __

Open risks and who accepted them:
