# Sources

Oracle NetSuite Help Center (docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/), read in
December 2026:

- Two-Factor Authentication (2FA) chapter (methods, which logins are affected, shared across
  accounts, SMS not mentioned): `chapter_N327688.html`
- Mandatory Two-Factor Authentication (2FA) for NetSuite Access (all account types, UI and API
  access, Require 2FA for All Roles overrides role settings, user credentials not usable by 2FA
  roles): `section_1532968056.html`
- Designate Two-Factor Authentication Roles (Setup > Users/Roles > Two-Factor Authentication Roles,
  Duration of Trusted Device options, permission, Customer Center excluded): `section_N328126.html`
- Permissions Requiring Two-Factor Authentication (2FA) (list of permissions, SAML takes
  precedence): `section_1515446005.html`
- 2FA for All Roles (enable path, effects, exceptions for SAML and OIDC): `article_44130215942.html`
- Managing Your Trusted Devices (Manage Trusted Devices in the Settings portlet, Restore 2FA
  options, trust shared across companies): `section_1493329951.html`
- Backup Codes for Two-Factor Authentication (2FA) (ten codes, single use, new set invalidates old):
  `section_1535124735.html`
- If You Lost or Replaced the Phone You Use for 2FA: `section_157169086167.html`
- Reset Your 2FA Settings: `section_1535124947.html`
- Passkeys (login, passkey as 2FA from 2026.2, three-month authenticator check): `article_0624120652.html`
- Authentication Overview (matrix with columns NetSuite Application, SuiteCommerce, SOAP, REST,
  RESTlets; OAuth 2.0 recommended; do not use user credentials for web services and RESTlets; TBA
  support ends 2028.2): `chapter_4369651411.html`
- NetSuite 2026.1 Release Notes, Authentication (PKCE for new authorization code integrations from
  2027.1): `section_158921905537.html`
- Update your 2FA Setup to Use Authenticator App (SMS and voice call 2FA support ended 1 March 2024):
  `section_42171640179.html`
- Preparing for Token-based Authentication (TBA) End of Support (2027.1 new integrations, tentatively
  2028.2 existing): `section_0525020842.html`
- SAML Single Sign-on overview (SP and IdP, requirements, IP rules): `chapter_N3825119.html`
- Complete the SAML Setup Page (Logout Landing Page, Primary Authentication Method, IdP metadata,
  path): `section_N3826794.html`
- Add SAML Single Sign-on Permissions to Roles (2FA ignored, procedure): `section_N3827316.html`
- Remove SAML Access to NetSuite: `section_N3827717.html`
- Interactions with NetSuite Using SAML (SP and IdP initiated, RelayState, single logout): `section_1520981877.html`
- Permissions for Inbound Single Sign-on Methods: `section_158206555854.html`
- Configure OpenID Connect (OIDC) in NetSuite (path, feature, client id and secret): `section_156503115372.html`
- User Access to NetSuite with OpenID Connect (login URLs, role): `section_156399919135.html`
- To change a user's password with the User Access Reset Tool (options, five consecutive incorrect
  passwords): `article_1216052719.html`
- Changing a User's NetSuite Password and Password Reset Tips for Administrators:
  `section_N323774.html`, `section_1512656886.html`
- Defining a Simple Login Audit Trail Search (a wrong 2FA code is a Failure): `section_1548084502.html`
- Enabling and Creating IP Address Rules (apply to SAML and OIDC logins): `chapter_4726612641.html`

## Not verified, phrased accordingly in the skill
- That Require 2FA for All Roles becomes automatic in 2027.1: seen only in a search snippet. Check
  the 2027.1 release notes.
- A fallback login or recovery path when the SAML identity provider is down. Not on the pages read:
  the break-glass advice is general practice.
- SAML attribute and user matching details, the SAML SSO FAQ answers (the page read had only an
  introduction), SAML SSO Permission Limitations, SAML access for center roles.
- What an administrator's 2FA reset does to trusted devices and backup codes.
- The automatic lockout duration.
- The two dates for RESTlet user-credential support on the Authentication Overview page.
