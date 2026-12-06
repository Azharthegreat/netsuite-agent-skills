# Sources

Oracle NetSuite Help Center (docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/), read in
December 2026:

- Login Audit Trail Overview (what it records, IP at session start only, simple and advanced
  search, saved searches with audiences and emailed results, drill-down to transactions, VPN
  limits): `section_N324233.html`
- Defining a Simple Login Audit Trail Search (filters, Status, 2FA code failure counts as
  Failure, View Login Audit Trail permission, Administrator default, Request URI examples):
  `section_1548084502.html`
- Defining an Advanced Login Audit Trail Search (criteria fields, results fields, actions):
  `section_1548084729.html`
- Using the Login Audit Trail (Detail column, NonceUsed, InvalidTimestamp, InvalidSignature):
  `section_1521211724.html`
- Logout Entries in the Login Audit Trail (ExplicitLogout, RoleSwitchLogout,
  SAMLIdPInitiatedLogout): `section_159282412990.html`
- TBA and the Login Audit Trail: `section_1534941538.html`
- OAuth 2.0 and the Login Audit Trail: `section_158323851171.html`
- NetSuite as OIDC Provider and the Login Audit Trail: `section_161243804050.html`
- RESTlets and REST Web Services Error Messages in the Login Audit Trail (21 names):
  `subsect_158324637123.html`
- Tracking User Logins (system notes record password changes with change types): `bridgehead_4591976836.html`
- Login Notification (acknowledgment recorded in the trail): `section_56135727646.html`
- Changing a User's NetSuite Password (User Access Reset Tool preferred as of 2019.2):
  `section_N323774.html`
- To change a user's password with the User Access Reset Tool (options, path, five consecutive
  incorrect passwords): `article_1216052719.html`
- Password Reset Tips for Administrators (60 minute reset link, customer role passwords):
  `section_1512656886.html`
- Viewing, Editing, Creating, and Revoking TBA Tokens (path, Revoke, Inactive versus revoked, deletion
  rules): `bridgehead_4249078810.html`
- Viewing and Revoking OAuth 2.0 Authorized Applications: `section_157960925955.html`
- Enabling and Creating IP Address Rules (applies to UI, SOAP, SAML, OIDC; not SuiteAnalytics
  Connect; IPv4, public; 2FA preferred): `chapter_4726612641.html`

Oracle Community (Oracle-hosted forum, Reported only):
- Threads on the 30 minute lockout and on an empty Detail column for UI password failures.

## Not verified, phrased accordingly in the skill
- Retention period of the Login Audit Trail: not stated on any page read.
- Whether a scheduled email works for a Login Audit Trail saved search.
- The lockout duration and administrator email on lockout.
- A UI way to terminate active sessions.
- The Date field id and the hour formula in Recipe 6.
- Menu path variation: some pages say Setup > Users/Roles > View Login Audit Trail, others say
  Setup > Users/Roles > User Management > View Login Audit Trail.
