# NetSuite Agent Skills

![Skills](https://img.shields.io/badge/skills-100-2ea44f) ![License: MIT](https://img.shields.io/badge/license-MIT-blue) ![SuiteScript 2.1](https://img.shields.io/badge/SuiteScript-2.1-0b6fb6) ![Claude Code](https://img.shields.io/badge/Claude%20Code-ready-d97757) ![Codex](https://img.shields.io/badge/Codex-ready-111111) ![Cursor](https://img.shields.io/badge/Cursor-ready-5b5bd6)

![NetSuite Agent Skills](assets/social-preview.png)

100 skills that teach Claude Code, Codex and Cursor how NetSuite actually behaves. An AI agent
left alone will happily invent an `N/` module member, send email from a free-text author, run a
Map/Reduce that swallows its errors, or deploy a whole FileCabinet when you meant one folder.
These skills give it the ordered checks, the real limits and the stop points a NetSuite
developer learns the hard way.

Every fact is checked against Oracle's NetSuite Help Center, and the sources are listed in each
skill's `references/sources.md`. Where Oracle's own pages are silent or disagree, the skill says
so and tells you what to confirm in your account. The Python checkers run offline, use only the
standard library and ship with their own tests. Every skill also went through an independent
review against the Help Center before release, and the errors it found were fixed.

**Contents:** [SuiteScript: script types](#suitescript-script-types) · [SuiteScript: modules and patterns](#suitescript-modules-and-patterns) · [SuiteScript: tooling and migration](#suitescript-tooling-and-migration) · [SuiteQL, saved searches and analytics](#suiteql-saved-searches-and-analytics) · [Records, customization and data](#records-customization-and-data) · [Accounting and finance](#accounting-and-finance) · [Order to cash](#order-to-cash) · [Procure to pay](#procure-to-pay) · [Inventory and manufacturing](#inventory-and-manufacturing) · [Integrations and authentication](#integrations-and-authentication) · [Deployment, releases and admin](#deployment-releases-and-admin) · [SuiteCommerce](#suitecommerce)

## SuiteScript: script types

| Skill | What it does |
| --- | --- |
| [suitelet-builder](skills/suitelet-builder) | Builds SuiteScript 2.1 Suitelets with N/ui/serverWidget forms, fields, sublists, buttons and an attached client script, with correct GET and POST handling, redirect after save, and the deployment choices... |
| [scheduled-script-builder](skills/scheduled-script-builder) | Designs SuiteScript 2.1 scheduled scripts that finish large jobs inside the 10,000 unit governance limit by checkpointing progress and re-queuing themselves with N/task, handles restarts, sets the... |
| [suitescript-mapreduce-builder](skills/suitescript-mapreduce-builder) | Designs and writes a SuiteScript 2.1 Map/Reduce script for a bulk job, with the right keys, idempotent writes, a summarize stage that reports every error, governance per stage and sane deployment settings. |
| [user-event-not-firing-triage](skills/user-event-not-firing-triage) | Ordered diagnosis for "my User Event script did not run" or "my Client script does not fire". |
| [suitescript-client-script-patterns](skills/suitescript-client-script-patterns) | Reviews and writes SuiteScript 2.1 Client Scripts and avoids the usual traps: fieldChanged loops from setValue, sourcing timing and postSourcing, sublistChanged re-entry, currentRecord versus record,... |
| [restlet-api-designer](skills/restlet-api-designer) | Design and write a SuiteScript 2.1 RESTlet that an outside system can call safely: verb handlers, input validation, one JSON envelope, error mapping, idempotency keys, governance checks, content types, auth... |
| [portlet-script-builder](skills/portlet-script-builder) | Writes and reviews SuiteScript 2.1 dashboard portlet scripts. |
| [mass-update-script-builder](skills/mass-update-script-builder) | Writes and reviews SuiteScript 2.1 Mass Update scripts (the each entry point), budgets governance per record, wires the script to a mass update with criteria and Preview, and sets a safe production run plan... |
| [workflow-action-script-builder](skills/workflow-action-script-builder) | Writes and reviews SuiteScript 2.1 Workflow Action scripts (onAction): what scriptContext holds (newRecord, oldRecord, workflowId, type), script parameters, the Return Type and Store Result In wiring, why... |
| [bundle-installation-script](skills/bundle-installation-script) | Writes and reviews SuiteScript 2.1 Bundle Installation scripts (beforeInstall, afterInstall, beforeUpdate, afterUpdate, beforeUninstall): the params each entry point gets, version checks, prerequisite... |
| [custom-gl-lines-plugin](skills/custom-gl-lines-plugin) | Designs, writes and tests a NetSuite Custom GL Lines plug-in (the customizeGlImpact interface) that adds lines to a transaction's GL Impact. |

## SuiteScript: modules and patterns

| Skill | What it does |
| --- | --- |
| [suitescript-truth-check](skills/suitescript-truth-check) | Checks SuiteScript 2.x files against a bundled, versioned catalog of real NetSuite N/ modules, module members, enum values, entry points and annotation values, and reports every name as valid, invalid or... |
| [suitescript-governance-guard](skills/suitescript-governance-guard) | Estimates NetSuite governance usage units for SuiteScript 2.x code before deployment. |
| [n-search-patterns](skills/n-search-patterns) | Writes and reviews SuiteScript 2.1 searches with N/search. |
| [n-record-dynamic-vs-standard](skills/n-record-dynamic-vs-standard) | Chooses and fixes standard versus dynamic mode in SuiteScript 2.1 N/record. |
| [sublist-line-handling](skills/sublist-line-handling) | Handles sublist lines safely in SuiteScript 2.1: getLineCount loops, findSublistLineWithValue, insertLine, removeLine in reverse order, editing item lines on a sales order, line identifiers (line index... |
| [n-task-orchestration](skills/n-task-orchestration) | Uses the SuiteScript 2.1 N/task module to start background work from a script: Map/Reduce and scheduled script deployments, CSV imports, saved search and SuiteQL exports, with task.checkStatus polling,... |
| [n-https-outbound-calls](skills/n-https-outbound-calls) | Writes and reviews SuiteScript 2.1 outbound HTTP calls with N/https (request, get, post, put, delete, and the promise forms): headers and body rules, the 5 second connect and 45 second payload timeouts,... |
| [suitescript-api-secrets](skills/suitescript-api-secrets) | Stores third-party credentials in NetSuite API Secrets (Setup > Company > Preferences > API Secrets, also called Secrets Management) and uses them from SuiteScript 2.x through https.createSecureString... |
| [n-cache-usage](skills/n-cache-usage) | Writes and reviews SuiteScript 2.1 code that uses the N/cache module. |
| [n-file-and-csv-generation](skills/n-file-and-csv-generation) | Writes and reviews SuiteScript 2.1 code that creates, saves, reads and attaches files with N/file, including CSV output with safe quoting and line endings. |
| [n-render-pdf-from-script](skills/n-render-pdf-from-script) | Writes and reviews SuiteScript 2.1 code that makes PDFs with N/render. |
| [netsuite-email-from-script](skills/netsuite-email-from-script) | Writes and reviews SuiteScript 2.1 code that sends email with N/email. |
| [suitescript-error-handling](skills/suitescript-error-handling) | Designs error handling for SuiteScript 2.1: error.create with name, message and notifyOff, try/catch patterns for each script type, what users see in the UI versus the Execution Log, N/log levels and the... |

## SuiteScript: tooling and migration

| Skill | What it does |
| --- | --- |
| [suitescript-unit-testing](skills/suitescript-unit-testing) | Sets up and writes Jest unit tests for SuiteScript 2.x with Oracle's SuiteCloud Unit Testing package (@oracle/suitecloud-unit-testing). |
| [suitescript-typescript-setup](skills/suitescript-typescript-setup) | Sets up TypeScript for SuiteScript 2.1 in an SDF (SuiteCloud) project. |
| [suitescript-1-to-2-migration](skills/suitescript-1-to-2-migration) | Plans and performs migration of SuiteScript 1.0 scripts to SuiteScript 2.1: the nlapi and nlobj to N/ module mapping, entry point mapping per script type, record and search API differences, standard versus... |
| [suiteflow-vs-suitescript-decider](skills/suiteflow-vs-suitescript-decider) | Decision guide for choosing between a SuiteFlow workflow, a workflow Custom Action script, a User Event script, a Client script, and a scheduled or Map/Reduce script, with a scoring rubric, the documented... |

## SuiteQL, saved searches and analytics

| Skill | What it does |
| --- | --- |
| [suiteql-cookbook](skills/suiteql-cookbook) | Ready-to-run SuiteQL recipes for common NetSuite questions (open sales orders, AR aging, inventory on hand by location, items with no sales, transactions by date, employees and roles, custom records, script... |
| [suiteql-from-saved-search](skills/suiteql-from-saved-search) | Translate a NetSuite saved search (criteria, joined fields, formulas, summary types) into an equivalent SuiteQL query, with the record type to table mapping, join paths, BUILTIN.DF display values,... |
| [saved-search-formula-cookbook](skills/saved-search-formula-cookbook) | Writes and fixes NetSuite saved search formulas. |
| [saved-search-summary-and-highlighting](skills/saved-search-summary-and-highlighting) | Builds NetSuite summary saved searches (Group, Count, Sum, Minimum, Maximum, Average), separates standard criteria from summary filters, adds conditional highlighting, sets Available Filters, and configures... |
| [saved-search-performance](skills/saved-search-performance) | Diagnose a slow NetSuite saved search or SuiteQL query with an ordered checklist (criteria, formula fields, "contains" filters, joined fields, summary vs detail, Use Expressions, date ranges, main line... |
| [suiteanalytics-workbook-guide](skills/suiteanalytics-workbook-guide) | Guides the design of SuiteAnalytics Workbook analyses: datasets and root record, joins and the row duplication they cause, criteria filters, formula fields versus calculated measures, pivot tables, charts,... |
| [system-notes-audit-queries](skills/system-notes-audit-queries) | Answers "who changed what, when, and how" in NetSuite using System Notes: the record System Notes subtab, the audit trail, a System Note saved search, SuiteQL on the systemnote table, the Deleted Record... |

## Records, customization and data

| Skill | What it does |
| --- | --- |
| [custom-record-designer](skills/custom-record-designer) | Designs a NetSuite custom record type before anyone creates it. |
| [custom-field-designer](skills/custom-field-designer) | Designs NetSuite custom fields on entity, item, transaction body, transaction column, CRM and other records. |
| [custom-segments-guide](skills/custom-segments-guide) | Decides between a NetSuite custom segment, a custom field, a class, department or location, or a custom record, and designs the segment when one is right. |
| [custom-transaction-types](skills/custom-transaction-types) | Design, deploy and script NetSuite custom transaction types (Customization > Lists, Records, & Fields > Transaction Types): styles (Basic, Journal, Header only, Sales, Purchase), statuses, GL impact,... |
| [external-id-strategy](skills/external-id-strategy) | Designs a NetSuite external ID scheme for integrations, migrations and CSV imports: which records support external IDs, uniqueness across record groups, case rules, setting them through CSV import, REST and... |
| [netsuite-csv-import-mapper](skills/netsuite-csv-import-mapper) | Plan a NetSuite CSV import before anyone clicks Import. |
| [netsuite-duplicate-detection](skills/netsuite-duplicate-detection) | Sets up and uses NetSuite Duplicate Detection and Merge for customers, vendors, partners and contacts: the feature and the Setup > Company > Duplicate Detection preferences, fields to match on, near match,... |
| [mass-delete-safely](skills/mass-delete-safely) | Plans and runs bulk deletion of NetSuite records safely: what the Mass Update deletes cover, which records cannot be deleted and why (linked transactions, closed periods, associated records, required... |
| [netsuite-script-log-triage](skills/netsuite-script-log-triage) | Read an exported NetSuite Script Execution Log CSV, group errors by type and message signature, count them per script and deployment, and surface SSS_USAGE_LIMIT_EXCEEDED, SSS_TIME_LIMIT_EXCEEDED,... |
| [advanced-pdf-freemarker-templates](skills/advanced-pdf-freemarker-templates) | Writes, fixes and reviews NetSuite Advanced PDF/HTML templates, the XML documents that mix FreeMarker and BFO markup. |
| [email-templates-guide](skills/email-templates-guide) | Build, test and debug NetSuite email templates (Documents > Templates > Email Templates) written in FreeMarker, and use them from SuiteScript (N/render mergeEmail), from the Send Email workflow action and... |

## Accounting and finance

| Skill | What it does |
| --- | --- |
| [period-close-checklist](skills/period-close-checklist) | Walks a NetSuite accounting period through the Period Close Checklist in dependency order: lock A/R, A/P, payroll and all, inventory reviews, intercompany adjustments, revalue open foreign currency... |
| [accounting-period-locking](skills/accounting-period-locking) | Explains NetSuite accounting period setup, the difference between locked and closed, the Allow Non-G/L Changes option, the Override Period Restrictions permission, and why transactions, CSV imports, scripts... |
| [revenue-recognition-arm](skills/revenue-recognition-arm) | Sets up and troubleshoots NetSuite Advanced Revenue Management (ARM): revenue arrangements and revenue elements, revenue recognition rules, fair value and allocation, forecast and actual revenue plans, the... |
| [intercompany-transactions](skills/intercompany-transactions) | Sets up and troubleshoots NetSuite OneWorld intercompany: intercompany customers and vendors (Represents Subsidiary), intercompany accounts, paired intercompany purchase and sales orders, standard and... |
| [multi-currency-revaluation](skills/multi-currency-revaluation) | Explains and troubleshoots NetSuite multiple currencies: base versus transaction currency, the Currency Exchange Rates list, exchange rate types, realized versus unrealized gain and loss, Revalue Open... |
| [journal-entry-import](skills/journal-entry-import) | Prepares, checks and troubleshoots journal entry CSV imports in NetSuite. |
| [gl-impact-troubleshooting](skills/gl-impact-troubleshooting) | Explains how to read the GL Impact page or subtab in NetSuite and works out why a transaction posted to the account, period, subsidiary or book it did. |
| [fixed-assets-management](skills/fixed-assets-management) | Explains and troubleshoots NetSuite Fixed Assets Management (FAM), the SuiteApp that tracks assets and depreciation. |
| [suitetax-setup](skills/suitetax-setup) | Sets up and troubleshoots NetSuite SuiteTax and explains how it differs from legacy tax. |
| [oneworld-subsidiary-setup](skills/oneworld-subsidiary-setup) | Plan and review NetSuite OneWorld subsidiary setup: hierarchy, elimination subsidiaries, base currency, nexus, subsidiary restrictions on roles, entities, accounts and items, multi-subsidiary customers and... |

## Order to cash

| Skill | What it does |
| --- | --- |
| [sales-order-lifecycle](skills/sales-order-lifecycle) | Explains NetSuite sales order statuses (Pending Approval, Pending Fulfillment, Partially Fulfilled, Pending Billing, Billed, Closed, Canceled), what moves an order from one to the next, approvals, item... |
| [invoice-payment-application](skills/invoice-payment-application) | Explains how NetSuite customer payments are applied to invoices, including partial payments, unapplied amounts and overpayments, credit memos and customer deposits applied on the payment, payment discounts... |
| [customer-deposits](skills/customer-deposits) | Explains NetSuite customer deposits: recording a deposit directly or from a sales order (Create Deposit), deposit statuses, applying a deposit to an invoice with a Deposit Application, unapplied deposits,... |
| [returns-rma-credit-memo](skills/returns-rma-credit-memo) | Walks the NetSuite customer return flow: return authorization (RMA) entry and approval, item receipt and restock, credit memo versus cash refund, applying credit memos, customer refunds, closing return... |
| [price-levels-and-pricing](skills/price-levels-and-pricing) | Explains how NetSuite decides an item price on a transaction line: Base Price, price levels, quantity pricing and schedules, customer Price Level, pricing groups, customer Item Pricing, Advanced Pricing... |
| [suitebilling-subscriptions](skills/suitebilling-subscriptions) | Explains NetSuite SuiteBilling for consultants and admins. |
| [drop-ship-special-order](skills/drop-ship-special-order) | Explains how NetSuite drop ship and special order items work end to end. |

## Procure to pay

| Skill | What it does |
| --- | --- |
| [purchase-order-approval](skills/purchase-order-approval) | Explains the ways to approve NetSuite purchase orders and why they get stuck. |
| [vendor-bill-matching](skills/vendor-bill-matching) | Explains how NetSuite matches vendor bills to purchase orders and item receipts. |
| [vendor-prepayments](skills/vendor-prepayments) | Explains the NetSuite Vendor Prepayments feature. |
| [expense-reports](skills/expense-reports) | Walks an admin or consultant through NetSuite expense reports end to end: enabling Expense Reports and Approval Routing, expense categories and their expense accounts, employee Expense Limit and Expense... |
| [landed-cost](skills/landed-cost) | Sets up and troubleshoots NetSuite Landed Cost: enabling the feature, creating landed cost categories, marking items Track Landed Cost, allocating freight, duty and insurance on an item receipt or vendor... |

## Inventory and manufacturing

| Skill | What it does |
| --- | --- |
| [item-fulfillment-troubleshooting](skills/item-fulfillment-troubleshooting) | Diagnoses why a NetSuite sales order cannot be fulfilled, in a fixed order: order status and approval, closed lines, line location, commit setting, committed versus available quantity, back orders,... |
| [inventory-adjustments-transfers](skills/inventory-adjustments-transfers) | Explains how to correct and move stock in NetSuite: inventory adjustment versus adjustment worksheet, basic inventory transfer versus transfer order (approval, fulfillment, in transit, receipt), what each... |
| [lot-and-serial-numbers](skills/lot-and-serial-numbers) | Covers lot numbered and serialized inventory in NetSuite: enabling Lot Tracking and Serialized Inventory, the Inventory Detail subrecord on item receipts, fulfillments, adjustments and transfers, expiration... |
| [bins-and-wms-basics](skills/bins-and-wms-basics) | Explains NetSuite bin management: enabling Bin Management or Advanced Bin / Numbered Inventory Management, creating bin records per location, Use Bins on items and locations, preferred bin, bin preferences,... |
| [assembly-work-orders](skills/assembly-work-orders) | Explains and troubleshoots NetSuite manufacturing records: assembly items, bills of materials (Advanced Bill of Materials records and revisions versus legacy embedded member lists), assembly builds versus... |
| [kits-and-matrix-items](skills/kits-and-matrix-items) | Chooses between item groups, Kit/Package items and matrix items in NetSuite and sets them up correctly. |
| [inventory-costing-methods](skills/inventory-costing-methods) | Explains NetSuite inventory costing methods (Average, FIFO, LIFO, Standard, Group Average, Specific, Lot Numbered), how cost moves on item receipts, fulfillments, adjustments and transfers, standard cost... |
| [reorder-points-demand-planning](skills/reorder-points-demand-planning) | Explains and troubleshoots NetSuite replenishment: reorder point and preferred stock level (manual and auto-calculated), lead time and safety stock settings and defaults, the weekly auto-calculation, the... |

## Integrations and authentication

| Skill | What it does |
| --- | --- |
| [suitetalk-rest-record-api](skills/suitetalk-rest-record-api) | Build and debug calls to the NetSuite SuiteTalk REST web services record API (/services/rest/record/v1): base URL with account id, create, read, update, delete, sublists and sub-resources, fields and... |
| [rest-suiteql-endpoint](skills/rest-suiteql-endpoint) | Run SuiteQL through the NetSuite REST endpoint (POST /services/rest/query/v1/suiteql) from an external program: the required Prefer transient header, the q body, bound parameters, limit and offset paging,... |
| [soap-to-rest-migration](skills/soap-to-rest-migration) | Plan and carry out a move from NetSuite SuiteTalk SOAP web services to REST web services: Oracle's announced SOAP endpoint retirement timeline (2025.2 last endpoint, 2027.1 no new integrations, 2028.2... |
| [netsuite-oauth2-m2m-setup](skills/netsuite-oauth2-m2m-setup) | Set up NetSuite OAuth 2.0 client credentials (machine to machine, M2M) from scratch and debug it when the token endpoint refuses you. |
| [token-based-auth-setup](skills/token-based-auth-setup) | Set up and debug NetSuite Token-Based Authentication (TBA) for REST web services, RESTlets and SOAP: enabling the feature, the integration record, role permissions (Log in using Access Tokens, User Access... |
| [integration-outbound-sync-pattern](skills/integration-outbound-sync-pattern) | Design a NetSuite to external system push that survives bursts, outages and duplicates: afterSubmit with N/https versus queueing changes to a custom outbox record processed by a Map/Reduce script,... |
| [integration-error-queue](skills/integration-error-queue) | Design an error and retry queue inside NetSuite for outbound integration calls, so a failed API call is stored, retried with backoff, dead-lettered after the limit, and surfaced by email and dashboard. |
| [netsuite-ai-connector-mcp](skills/netsuite-ai-connector-mcp) | Set up, secure and troubleshoot the NetSuite AI Connector Service (MCP server), the MCP Standard Tools SuiteApp and custom MCP tools, so an AI client such as Claude or ChatGPT can query and update NetSuite... |

## Deployment, releases and admin

| Skill | What it does |
| --- | --- |
| [sdf-deploy-preflight](skills/sdf-deploy-preflight) | Check a SuiteCloud (SDF) project before suitecloud project:deploy so the deploy does not overwrite more than intended, miss a script file, or fail late. |
| [netsuite-change-ship-discipline](skills/netsuite-change-ship-discipline) | A workflow for shipping a NetSuite fix or change without deploy loops or "it should work" claims: all test cases written first, one change set, one sandbox deploy, evidence for every case, then a release... |
| [netsuite-sandbox-refresh-checklist](skills/netsuite-sandbox-refresh-checklist) | Plan and verify a NetSuite sandbox refresh so nothing real gets emailed, charged or called, and nothing you built is lost. |
| [release-upgrade-checklist](skills/release-upgrade-checklist) | Prepare for and regression test a NetSuite twice-yearly release (for example 2027.1) using a Release Preview account: read the release notes, inventory customizations, test scripts, workflows, integrations,... |
| [feature-enablement-impact](skills/feature-enablement-impact) | Assess what turning on a NetSuite feature at Setup > Company > Enable Features will change, which features cannot be turned off again, what they depend on, and what to test first in a sandbox. |
| [application-performance-management](skills/application-performance-management) | Use NetSuite's Application Performance Management (APM) SuiteApp to find slow scripts, workflows, saved searches and integrations. |
| [netsuite-role-permission-audit](skills/netsuite-role-permission-audit) | Audit a NetSuite custom role for least privilege, and answer "why can't user X do Y" by checking permission levels, restrictions, script deployment audience and Execute As Role, saved search and web... |
| [login-audit-investigation](skills/login-audit-investigation) | Investigate NetSuite sign-in activity with the Login Audit Trail: failed logins, odd IP addresses, roles and hours, locked users, token and OAuth 2.0 integration logins, and what to restrict or revoke when... |
| [two-factor-and-sso](skills/two-factor-and-sso) | Plan and troubleshoot NetSuite two-factor authentication (2FA roles, trusted devices, authenticator apps, backup codes, passkeys) and single sign-on (SAML 2.0, OpenID Connect), including how they affect... |
| [netsuite-customer-web-access](skills/netsuite-customer-web-access) | Grant or fix web store and Customer Center login access for a NetSuite customer or one of its contacts, from the parent customer's Access subtab, with the right role, website assignment and password method,... |

## SuiteCommerce

| Skill | What it does |
| --- | --- |
| [sca-extension-scaffold](skills/sca-extension-scaffold) | Scaffold a SuiteCommerce or SuiteCommerce Advanced (SCA) extension with the Extension Developer Tools (gulp extension:create, extension:create-module, extension:local), then lay out manifest.json, the... |
| [sca-extension-deploy-checklist](skills/sca-extension-deploy-checklist) | Safe deploy and activation of a SuiteCommerce or SCA extension: fetch the target account first, deploy to a sandbox or development domain, activate only the Extensions selection in Extension Manager without... |
| [sca-theme-customization](skills/sca-theme-customization) | Customize a SuiteCommerce or SuiteCommerce Advanced (SCA) theme with the Theme Developer Tools (gulp theme:fetch, theme:deploy --create, theme:local, theme:deploy, validate), override templates and Sass,... |
| [sca-ss2-service](skills/sca-ss2-service) | Build a SuiteScript 2 (SS2) backend service for a SuiteCommerce or SCA extension: the hand-written Module.Service.ss file, a backend model, the frontend SCModel that calls it with Utils.getAbsoluteUrl(...,... |
| [suitecommerce-storefront-verify](skills/suitecommerce-storefront-verify) | Verify a SuiteCommerce or SCA storefront change in a real browser with Playwright: log in as a test customer first, prove the session is logged in, then run each test case with screenshots, console and... |
| [suitecommerce-seo-setup](skills/suitecommerce-seo-setup) | Set up and troubleshoot SEO on a SuiteCommerce or SuiteCommerce Advanced store: SEO Page Generator (server-side rendering for crawlers) and the seodebug=T check, item URL components and aliases, page title... |

## Install

| Agent | Skills directory |
| --- | --- |
| Claude Code | `~/.claude/skills/` (or `.claude/skills/` inside a project) |
| Codex | `~/.codex/skills/` |
| Cursor | `.cursor/skills/` inside a project |

```bash
git clone https://github.com/Azharthegreat/netsuite-agent-skills.git
cp -r netsuite-agent-skills/skills/* ~/.claude/skills/
```

Run a skill's tests:

```bash
cd skills/sdf-deploy-preflight && python -m unittest discover -s tests
```

## Ground rules every skill follows

- **Sandbox first, production on your yes.** Deploys, imports, mass updates and deletes stop
  for explicit approval.
- **Real APIs only.** Unverified details are labelled, never guessed.
- **No account data.** Examples use placeholders such as `TSTDRV1234567` and `customscript_example`.

Wrong fact, or a NetSuite behaviour that changed? Open an issue with the Help Center link.
Stars help other NetSuite developers find the repo.

More skills for coding agents: [agent-skills](https://github.com/Azharthegreat/agent-skills).

## License

MIT. See [LICENSE](LICENSE). Not affiliated with Oracle. NetSuite and SuiteScript are
trademarks of Oracle.

Built by [Muhammad Azhar](https://github.com/Azharthegreat), NetSuite architect for 10+ years ·
[LinkedIn](https://www.linkedin.com/in/azharthegreat/) ·
ORCID [0009-0003-4054-6614](https://orcid.org/0009-0003-4054-6614)
