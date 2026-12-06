# Sources

Oracle NetSuite Help Center (docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- Refreshing Sandbox Accounts (what is copied, availability, activation deletes the old copy): `section_N334348.html`
- Data That is Not Copied from Production to Sandbox (domains, hard-coded links, Customer Center
  roles, SAML, system notes, deleted records, workflow history, TBA tokens, OAuth 2.0, campaign
  history): `section_1516026974.html`
- NetSuite Sandbox FAQ (irreversible, cannot cancel, snapshot date, upgrade timing, Access After
  Sandbox Refresh, 2FA shared): `chapter_4714508173.html`
- Setting Preferences for Sandbox Email (Send Email To, Do Not Send Emails, revert on refresh,
  exceptions): `section_N334772.html`
- Features Available for Limited Testing in Sandbox Accounts (scheduled scripts, Map/Reduce,
  payments, card numbers, NetSuite Connector, web store): `subsect_164330096846.html`
- Credit Card Processing in Your Sandbox After a Refresh (re-enter profile credentials): `section_1516027026.html`
- Sandbox Refresh Impact on Bundles (bundles, preserving changes, SDF as preferred method): `section_N3405932.html`
- OAuth 2.0 Client Credentials Setup (setup cleared on refresh): `section_162686838198.html`

Community and partner (Reported rows only):
- Oracle community threads and partner guides on re-scheduling scripts after a refresh and on
  integration records being copied. Oracle's own pages state the scheduled-script behaviour for
  Scheduled SuiteScripts and Map/Reduce; they do not cover every script type.

Not verified and phrased accordingly in the skill:
- Exact File Cabinet behaviour on refresh (inferred from "a refresh completely replaces the
  content").
- Exact menu paths for script status lists, which differ slightly by account configuration.
- Whether integration records are copied; stated as Reported.
