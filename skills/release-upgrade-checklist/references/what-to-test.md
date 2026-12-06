# What to regression test

Source structure: Oracle's Suggested Test Plan lists eight sections (business workflows, custom
reports queries and forms, other customizations, SuiteScript deployments, SOAP web services
integrations, installed SuiteApps, web store, SuiteAnalytics Connect). Items marked "added" are
this skill's suggestions, not Oracle's documented steps.

## 1. Business workflows (start here)
Run each from the first click to the last record: quote or sales order to cash, purchase to pay,
returns and credits, inventory adjustments and transfers, period close steps, payroll or bank
file exports. Include bulk operations: billing, shipping, fulfillments (Oracle's list). One
worksheet per workflow in Oracle's downloadable template (`ReleasePreviewTestPlan_Template.xls`
per the Suggested Test Plan page).

## 2. Scripts (Customization > Scripting > Script Deployments)
- List every deployment in a spreadsheet and test each one (Oracle).
- Read each script's description or code first so you know what a correct run looks like.
- For a server script that misbehaves: put the deployment in testing mode and use the SuiteScript
  debugger (Oracle).
- Read the SuiteScript section of the release notes for API changes and test scripts that use the
  affected APIs.
- Scheduled and Map/Reduce deployments do not run on their schedule in Preview: run them
  manually (Oracle). Compare record counts and the Execution Log with production.
- Added: User Event scripts on the record types in your workflows (before load, before submit,
  after submit), client scripts on the same forms, Suitelets and RESTlets called by other systems.
- Added: scripts still on SuiteScript 1.0 or `@NApiVersion 2.0` and `2.x`, which are on the
  retirement path (see `release-notes-triage.md`). Enabling the 2.1 runtime at account level to
  trial them is described in Oracle's SuiteScript 2.1 transition pages.

## 3. Workflows (SuiteFlow)
Oracle states SuiteFlow can be fully tested in Preview and that scheduled workflows do not run
automatically but can be tested manually. Test state transitions, conditions on custom fields,
custom actions, and any workflow that sends email (see the email notes in `preview-limits.md`).

## 4. Integrations
- Inventory each: system, direction, protocol (SOAP, REST, RESTlet, SuiteAnalytics Connect, file
  drop, connector), credential type, role, owner.
- Credentials are not copied: TBA tokens and OAuth 2.0 authorizations must be created again in
  Preview. SAML configuration is not copied. Use Preview-specific credentials in the external
  system's test tenant.
- SOAP web services: requests and responses are accessible for one day in Preview (Oracle),
  so capture evidence promptly. The WSDL and endpoint URLs are account specific: use the
  account-specific domain.
- SuiteAnalytics Connect: the host name for Preview contains "rp" (Oracle).
- NetSuite Connector: one connector account cannot be connected to production, sandbox and
  Preview at once (Oracle).
- Never point Preview at a production endpoint of the other system: payments, shipping labels and
  similar services take "no action" in Preview, but your own custom calls will happen.
- Added: for each integration, one happy path call and one failure path (bad data, expired token),
  both directions, and check the error is visible (see `integration-error-queue`).
- Added: confirm the integration's authentication method against the release notes (see
  `release-notes-triage.md`).

## 5. Reports, searches, forms
Oracle's checklist: run the same report or search in production and Preview on the same date range
and compare filtering, sorting, formula columns and totals; shorten date ranges if slow. Export
and list transaction forms, entry forms, custom record types, segments, fields, saved reports,
saved searches, workbooks and datasets. For forms: open and save a record, check defaults, field
visibility and order, and linked scripts. For custom record types: add, delete, parent links and
formulas. For dashboards: KPIs, scorecards, snapshots, portlets and Suitelets.

## 6. PDFs and printing (added)
Oracle's checklist pages do not cover PDF output. Generate the same document from the same
production record copy in both accounts: invoice, packing slip, purchase order, statement, check,
custom Advanced PDF/HTML templates (Customization > Forms > Advanced PDF/HTML Templates). Compare
page count, fonts, logo, custom fields, totals, page breaks and any multi-currency or
multi-language variants. Templates that call custom data sources or scripts need the script
deployment checked too. Oracle's Advanced PDF/HTML Templates page notes that new enhancements go to
advanced printing and the older Transaction Form PDF and HTML Layouts will be removed in a future
release: confirm which of your forms still use the old layouts.

## 7. SuiteApps and bundles
List every SuiteApp, third-party included. Tell each provider your Preview dates and test the
critical workflows that use them. Managed bundle upgrades are not pushed to Preview: install the
needed upgrade manually. Bundles install only into Preview, never out of it. Bundle limitations
do not apply to SuiteApps installed from SDF as files (Oracle).

## 8. SuiteCommerce and web stores
- Domains are not copied. Create a new unique domain for Preview (duplicate domains raise an
  error) and set it up with someone who has DNS experience (Oracle). Do not reuse a production
  domain.
- Then: home page, category and search, product detail, cart, checkout with a test card (real
  card numbers are replaced by test numbers), login and registration for a test customer, order
  history, My Account, guest checkout.
- Hard-coded absolute links to the production domain may still point at production. Check
  content and extension links (verify in your account).
- Extensions and customizations: confirm deployed extensions load, theme and custom modules render,
  and the Customer Center role of the test customer is assigned (added: role assignments for
  customer users may need re-granting, verify in your account).
- Add: performance feel on the first page loads; Preview hardware differs.
- Add: SSO or SAML for storefront login is not copied; configure separately.

## 9. Authentication and access
Two-factor settings are shared with production, so users do not re-enroll (Oracle). SAML is not
copied. Check one login per role family, one integration login per method, and the
token-based and OAuth 2.0 flows after recreating credentials.

## 10. Payments, shipping, email
"No actions taken" features accept the call without sending money, mail or labels (Oracle). Test
that the transaction records and statuses are right, not that money moved.
