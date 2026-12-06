---
name: release-upgrade-checklist
description: Prepare for and regression test a NetSuite twice-yearly release (for example 2027.1) using a Release Preview account: read the release notes, inventory customizations, test scripts, workflows, integrations, SuiteCommerce and PDFs, and log results. Use when someone says "NetSuite release preview", "upgrade next week what should we test", "2027.1 release", "release notes review", "will the upgrade break our scripts", "scripts stopped working after the upgrade", or "deprecation notice".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite release upgrade checklist

NetSuite upgrades every account to a new version twice a year, on a date you can see but not
move far. A customization that depended on a quirk, an integration that depended on a login
method, or a PDF template with a changed font can break the day production upgrades. The
protection is a Release Preview account, a plan that covers your own business workflows (not
the new features), and a habit of reading the release notes for what is ending. This skill
turns that into a checklist with evidence.

## When to use
- Oracle announced the next release and the Release Preview account is available or requested.
- A release note or email mentions an end of support or a changed permission.
- Something broke right after an upgrade and you need the first checks.
- You are building a standing regression pack for the account.

## Workflow
Requesting a preview, giving users access, disabling scheduled events in production, and any
change in production stop for the user's yes. Release Preview is isolated: what you do there is not
copied to production.

1. **Find the dates.** The upgrade date for your account is in the What's new in the Suite portlet.
   Release Preview access ends on that date, or after 14 consecutive days without a login, when
   the account is purged. Oracle's page for the release in question states the current timings.
2. **Request the account.** An Administrator opens Setup > Company > Release Preview in production
   (or in a sandbox, to test in that sandbox's data) and clicks Request Release Preview.
   Oracle states creation takes about 5 to 7 calendar days, depending on size and demand.
   An email goes to Administrators when it is ready. Log in through the same URL as production
   and pick the role marked Release Preview, or use the Release Preview Login icon in the portlet.
3. **Read the notes before testing.** Open the release notes and the Sneak Peeks (links in the
   Help Center What's New section). Sort every item into three piles with
   `references/release-notes-triage.md`: ends or changes something we use, new feature (ignore for
   testing), unrelated. Anything in the first pile becomes a test row.
4. **Inventory what you run.** Script deployments (Customization > Scripting > Script
   Deployments), workflows, saved searches and reports, forms, Advanced PDF/HTML templates,
   integrations and the credentials each uses, installed SuiteApps and bundles, web store
   domains and extensions. Use `templates/release-upgrade-checklist.md` as the working sheet.
5. **Know what Preview does not copy.** TBA tokens and OAuth 2.0 authorizations, SAML
   configuration, web store domains, real card numbers, SSN and TIN values, and scheduled script
   timing. Full lists: `references/preview-limits.md`. Set these up in Preview before testing the
   thing that needs them, or the failure you see is the missing setup.
6. **Test by workflow, not by feature.** Order to cash, procure to pay, period close, returns,
   payroll export, month-end reports: each from the first click to the last record. Cover the
   areas in `references/what-to-test.md`: scripts, workflows, integrations, SuiteCommerce,
   PDFs, reports, SuiteApps, SOAP and REST clients.
7. **Record evidence.** For every row: PASS, FAIL or Not verified, the record id or file name that
   proves it, the tester, the date. A row nobody ran is Not verified, not PASS.
8. **Report defects.** Oracle's route: Support by phone or a case from SuiteAnswers inside the
   Release Preview account, so the case is tied to that account. Include the account id, the
   record, steps and the production result for comparison.
9. **Plan the cutover.** Oracle's preparation page says to note the scheduled events that run in
   production, disable them before the production upgrade and re-enable them after. That is a
   production change: list them, get the user's yes, assign an owner for both steps.
10. **After the upgrade.** Re-run a short smoke list in production (login, one order, one
    integration call, one PDF, one scheduled script run). Check the Execution Log and the
    integration dashboards. Close the sheet with counts of PASS, FAIL and Not verified.

## Rules
- You are not expected to test new features. Oracle says the goal is your business workflows.
- Preview is a copy as of a snapshot date: data and performance differ from production. Compare
  results on a date range that exists in both. The first runs of a process can be slow.
- Scheduled scripts and Map/Reduce deployments are copied to Preview but do not run on their
  schedule: run them by hand. Scheduled script testing on a real schedule is only possible in a
  sandbox (Oracle).
- Email is restricted in Preview: saved searches are set inactive, scheduled reports do not send
  email, and campaigns are limited. Do not conclude that an email workflow is broken without
  checking the notes in the "Features Available for Testing" page.
- Managed bundle upgrades are not pushed to Preview. Bundles install only Preview to Preview
  or from production, sandbox or development into Preview, never out. Copy to Account is not
  supported there.
- A tester who reports "works" must name the record. "Looked fine" is not evidence.
- SuiteScript versions are on a published path to SuiteScript 2.1 only. Put an inventory of
  scripts that are not 2.1 on every release sheet. Dates are in `references/release-notes-triage.md`.
- Authentication is changing too: new integrations cannot use token-based authentication from
  2027.1, and from 2027.1 PKCE is required for all new integrations that use the OAuth 2.0
  authorization code grant flow. Existing integrations without PKCE remain functional (2026.1
  release notes, Authentication). Verify the current wording each release.
- Never run the cutover steps from memory. Re-read the Help Center page for that release.

## Output
- The filled `templates/release-upgrade-checklist.md` (inventory, dates, owners, test rows).
- A triage list of release note items that touch the account, each with a test row or a reason it
  does not apply.
- Defect list with Support case numbers.
- A go or no-go line for the cutover with the Not verified rows named.

## Example
Request: "2027.1 Release Preview is ready, we have two integrations, a SuiteCommerce site and custom
invoice PDFs."

Answer shape: dates from the portlet, Preview request done by an Administrator. Triage: the notes
list the end of new TBA integrations and PKCE for new authorization code integrations, one
integration uses TBA today, so a row to plan its move to OAuth 2.0 (with PKCE if it uses the
authorization code flow). Preview setup: create new tokens or authorizations, set a new
web store domain, enter test credentials in payment profiles. Test rows: sales order to invoice with
the custom PDF compared with production, the two integrations' calls in both directions, the web
store cart to order on the Preview domain, six script deployments run by hand, three saved
searches compared on the same date range. Open items: "Not verified: the nightly Scheduled
script, it cannot run on schedule in Preview."
