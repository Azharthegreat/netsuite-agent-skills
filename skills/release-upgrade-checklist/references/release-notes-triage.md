# Reading release notes and watching deprecations

## Where Oracle publishes what
From the Help Center page "Finding Out What's New in NetSuite":
- **Sneak Peeks:** previews of significant features before a version ships.
- **Release Notes:** all changes in the version, including new features, preferences, enhancements and
  resolved issues. Each release has its own book, for example "NetSuite 2026.2 Release Notes".
- **Monthly Releases:** selected enhancements between scheduled upgrades. Read these too: a
  monthly change can alter behaviour between the two big releases.
- **Help Center Weekly Updates:** topics added or changed per Help Center build.
- **Release Preview Guide:** the test plan, template and account details.
- The What's new in the Suite portlet in the account: upgrade date, Release Preview login,
  Sneak Peeks link.

Oracle's "Release Preparation" topic recommends: review the release notes, watch the New Release
portlet, log in to Release Preview several weeks before the upgrade, notify users with a service
release notification, and report issues from the Preview account.

## Triage method (30 to 60 minutes per release)
1. Open the release notes book. Go through the table of contents by area. You only need the areas
   you use: your SuiteCloud (SuiteScript, SuiteTalk, authentication, SDF), accounting, order
   management, commerce, analytics.
2. For each entry, put it in one pile:
   - **Ends or changes something we use.** Words to search for: end of support, no longer,
     deprecated, removed, required, will be replaced, permission, "effective", "must", "starting in".
   - **New feature.** Not tested unless someone wants it (Oracle does not expect testing it).
   - **Unrelated.**
3. For the first pile, write one test row: what we use, which record or script or integration,
   how to prove it still works, owner.
4. Search the notes for each of your integrations' names and each SuiteApp name.
5. Search the SuiteScript and SuiteTalk sections for the modules and record types your scripts
   and clients use.
6. Check "Upcoming" or the previous release's notes for items marked as changing in this one. Oracle
   announces some changes a release ahead (the 2026.1 notes list changes due in 2027.1).

## Known timelines (as read on Oracle's pages in December 2026)
Check the live pages: Oracle can revise dates.

| Topic | Oracle statement | Page |
|---|---|---|
| SuiteScript 2.1 | 2026.2: SuiteScript 2.1 becomes the standard scripting model. 2027.1: SuiteScript 1.0 enters end-of-life support, critical issues only. 2028.1: 1.0 scripts cannot be deployed in new accounts, remain deployable in existing ones, and 2.0 and 2.x scripts run as 2.1 by default. 2028.2: all new and existing scripts must use SuiteScript 2.1, legacy versions will no longer run | 2026.2 Release Notes, SuiteScript section (`section_N3949604.html`). The "Transitioning To SuiteScript 2.1" topic (`article_7161922360.html`) words the 2028.2 point as expected. |
| Token-based authentication | From 2027.1 new integrations cannot be created with TBA for SOAP, REST and RESTlets. Support for existing TBA integrations ends later, tentatively 2028.2. SuiteAnalytics Connect is not affected. Migrate to OAuth 2.0. Connectors may need a configuration or version update | "Preparing for Token-based Authentication (TBA) End of Support" (`section_0525020842.html`) |
| OAuth 2.0 | "As of NetSuite 2027.1, PKCE parameters will be required for all new integrations that use the OAuth 2.0 authorization code grant flow. Existing integrations without PKCE will remain functional." Before that, PKCE was optional for private clients and required for public clients | 2026.1 Release Notes, Authentication (`section_158921905537.html`, book `chapter_N3944673.html`) |
| SOAP web services | Oracle Community has a post "Prepare your SOAP integrations for new permissions in NetSuite 2027.1". Not read: check the 2027.1 notes | Oracle Community |
| Advanced printing | Enhancements go only to advanced printing, older Transaction Form PDF and HTML layouts will be removed in a future release (no date read) | Advanced PDF/HTML Templates (`chapter_4453550706.html`) |
| SMS 2FA | Support for 2FA by SMS or voice call ended on 1 March 2024 (see the `two-factor-and-sso` skill) | Two-factor authentication pages |

Add to this table in your own sheet each release, with the date you read it.

## What to do with an end-of-support item
1. Inventory what uses it (scripts by annotation or by search of source, integrations by credential
   type, forms by layout type).
2. Rank by business impact and by date.
3. Plan the move in a sandbox, test the same move in Release Preview.
4. Record owner and target release in the sheet.
5. Do not wait for the final date: connectors and third-party SuiteApps need their own release
   cycle, and Oracle states some may need a version update.

## After an upgrade breaks something
First checks, in order:
1. Execution Log of the script, and the Login Audit Trail Detail column for an integration
   (see `login-audit-investigation`).
2. Release notes of the version just applied: search the area.
3. Whether the same action works in a sandbox that is still on the previous release, if
   sandboxes upgrade on a different schedule (verify in your account).
4. SuiteAnswers and the Oracle Community for the error text.
5. A Support case with the failing record, steps, and the time of the first failure.
