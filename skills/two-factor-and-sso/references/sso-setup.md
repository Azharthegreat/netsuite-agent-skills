# SSO setup notes: SAML 2.0 and OpenID Connect

Read from Oracle's Help Center in December 2026. Anything marked "verify" was not on the pages read.
Changing SSO settings can lock users out: do it in a sandbox first and keep an administrator
route that does not depend on the identity provider.

## SAML 2.0 (inbound)
Overview: NetSuite is the service provider (SP). The identity provider (IdP) issues assertions. They
exchange SAML XML metadata to form a circle of trust. Any SAML 2.0 compliant application can be
the IdP. Users already signed in at the IdP go straight to their NetSuite Home page. Both
SP-initiated and IdP-initiated flows are supported, and single logout is supported for the UI and
Commerce web stores.

| Step | Where | Notes |
|---|---|---|
| 1. Enable the feature | Setup > Company > Setup Tasks > Enable Features, SuiteCloud subtab, Manage Authentication, SAML Single Sign-on | Then Save |
| 2. Permissions to configure | Administrator, or a role with the Set Up SAML Single Sign-on permission (Full) | |
| 3. Permission for users | Add the SAML Single Sign-on permission to the role users will use: Setup > Users/Roles > Manage Roles, Customize the role, Permissions, Setup subtab | Oracle suggests giving the customized role an identifiable name. Two SAML permissions exist (see SAML SSO Permissions). If the role was 2FA required, the 2FA requirement is ignored |
| 4. Give the IdP NetSuite's metadata | Setup > Integration > SAML Single Sign-on (SP metadata and URL) | Some IdPs list NetSuite as a prebuilt application, others need a manual SAML SP |
| 5. Complete the SAML Setup page | Same page | Logout Landing Page (required); Primary Authentication Method (optional); IdP metadata by URL or file upload |
| 6. Map users | IdP metadata and SAML attributes: see Oracle's "IdP Metadata and SAML Attributes" (not read) | Verify how the user is matched in your IdP setup |

Primary Authentication Method: unchecked (default), a SAML user who clicks a NetSuite link
without a session lands on the NetSuite login page, which fails for users who do not know a NetSuite
password. Checked, they are sent to the IdP login page when the link carries the account id (the
`c` or `compid` parameter or an account-specific domain) or when they have signed in before, and
after session timeouts. The original URL is passed as RelayState (only to NetSuite pages, not
external ones). Oracle's page does not describe a fallback login URL if the IdP is down: verify with
Support or in your account before depending on one.

Other facts: SAML access to the NetSuite UI follows company and employee IP restrictions; it does not
apply to web stores or websites (those have their own SAML subtab on the Web Site Setup page's
SSO tab). SAML configuration is not copied to sandboxes or Release Preview. Changing IdP data later:
"Update Identity Provider Information in NetSuite". Removing SAML: remove the permission from the
roles, or inactivate the SAML roles, or disable the feature, or remove IdP metadata on the SAML Setup
page. Oracle's removal page does not describe what happens to users afterwards.

## OpenID Connect (inbound)
| Step | Where | Notes |
|---|---|---|
| 1. Enable the feature | Setup > Company > Setup Tasks > Enable Features, SuiteCloud subtab, Manage Authentication, OpenID Connect (OIDC) Single Sign-on | |
| 2. Register NetSuite with the provider | In the OIDC provider (a certified provider per the OpenID Foundation list) | Register NetSuite as a relying party, assign the application. You need client id, client secret and the configuration URL |
| 3. Configure NetSuite | Setup > Integration > Manage Authentication > OpenID Connect (OIDC) Single Sign-on | Needs Administrator or the Set Up OpenID Connect (OIDC) Single Sign-on permission. Optional post-logout redirect URL must match the provider |
| 4. Roles | Give the role the OpenID Connect (OIDC) Single Sign-on permission | Users pick that role on My Roles |

Login: from the provider's portal, or from the account-specific URL `https://<accountID>.app.netsuite.com/app/login/secure/oidc.nl`
(Customer Center roles use `oidcprivate.nl`). NetSuite remembers the method after an OIDC login and
sends deep links to the provider's login form. Provider-initiated logout is not supported;
relying party initiated logout is supported since 2020.2. With OIDC, 2FA is ignored for the role
as with SAML. Web store OIDC is configured separately, on the SSO tab of the web site setup page.

NetSuite as OIDC provider (outbound) is the only outbound SSO method and uses a separate setup. Its
logins appear in the Login Audit Trail with the Token-based Application Name and Detail fields.

## Checks after setting up SSO
| # | Check | Result |
|---|---|---|
| 1 | One test user signs in from the IdP portal and lands on Home with the right role | |
| 2 | Same user opens a deep link with no session | |
| 3 | Session timeout then link: where do they land | |
| 4 | Logout: lands on the Logout Landing Page | |
| 5 | A user without the SAML or OIDC permission is not affected | |
| 6 | An administrator route that does not use SSO still works | |
| 7 | An IdP outage is simulated (metadata removed in a sandbox): users and administrators recover per the runbook | |
| 8 | MFA is enforced at the IdP for the test user (NetSuite 2FA is ignored for SSO roles) | |
| 9 | IP Address Rules, if used, allow the user's address | |
| 10 | Integrations unchanged: tokens still work | |

Not verified from Oracle pages: SAML attribute mapping details, emergency login URLs, the SAML
SSO FAQ answers, and how roles with both SSO and non-SSO routes behave. Read those pages or ask Support.
