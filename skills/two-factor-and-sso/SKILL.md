---
name: two-factor-and-sso
description: Plan and troubleshoot NetSuite two-factor authentication (2FA roles, trusted devices, authenticator apps, backup codes, passkeys) and single sign-on (SAML 2.0, OpenID Connect), including how they affect integrations (tokens and OAuth 2.0 instead of passwords) and how to recover locked-out users. Use when someone says "enable 2FA in NetSuite", "2FA required roles", "lost my authenticator phone", "backup codes", "set up SSO with Okta or Entra", "SAML NetSuite", "OIDC login NetSuite", "integration broke after 2FA", "admin locked out of NetSuite", or "reset 2FA for a user".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Two-factor authentication and SSO

Turning on 2FA or SSO is a few clicks. The trouble comes after: a script user that logged in
with a password stops working, an administrator loses a phone and nobody can reset it, the identity
provider has an outage and nobody can reach NetSuite, a sandbox refresh drops the SAML setup.
This skill gives the order of work, the integration rules, and the recovery paths.

## When to use
- Choosing which roles need 2FA, or preparing for the account-wide requirement.
- Setting up or changing SAML or OpenID Connect sign-in.
- An integration, RESTlet client or SuiteAnalytics Connect job fails after a 2FA or SSO change.
- A user cannot sign in (lost phone, no backup codes, wrong role, locked out).

## Workflow
Changing which roles need 2FA, enabling Require 2FA for All Roles, enabling SSO, editing the SAML
setup page, resetting a user's 2FA and removing SAML are account changes that can lock people out.
Do them in a sandbox first where the feature exists there, state the effect, and wait for the
user's yes before production.

1. **Inventory how each party signs in.** Three lists: people using the UI (roles, SSO or
   password), integrations (protocol and credential type, which role), and emergency
   accounts. Use the Login Audit Trail (see `login-audit-investigation`) to find integrations that
   still log in with a user and password.
2. **Fix integrations before enforcing 2FA.** Oracle states 2FA-required roles cannot use user
   credentials for API authentication, and its authentication page says not to use user credentials
   for web services or RESTlets. Move each integration to a token: OAuth 2.0 for REST web services and
   RESTlets (recommended), token-based authentication for SOAP (OAuth 2.0 does not work with SOAP),
   OAuth 2.0 for SuiteAnalytics Connect. Table and dates in `references/integration-auth.md`. Test in a
   sandbox with the integration's own role.
3. **Choose the 2FA scope.** Setup > Users/Roles > Two-Factor Authentication Roles: tick 2FA
   required for each role, set Duration of Trusted Device (per session, 4, 6, 8 or 12 hours, or 1 to
   30 days). Administrator and roles with highly privileged permissions are mandatory and cannot be
   switched off. Or enable Require 2FA for All Roles (Setup > Company > Enable Features, Company
   subtab, Access section) to cover every Employee, Vendor and Partner role. It cannot apply to
   Customer Center roles. Reported: the all-roles setting is planned to become automatic in
   2027.1, with an option for administrators to disable it. Verify in the 2027.1 release notes.
4. **Enroll people before the cut-over.** Users in required roles set up an authenticator app
   (any OATH TOTP app) at next login and receive ten one-time backup codes. SMS and voice call
   support ended on 1 March 2024. Passkeys (FIDO2) can serve as the second factor from 2026.2 if the
   administrator has not disabled Passkey as 2FA, and NetSuite still asks for an authenticator
   code every three months. Backup codes: tell users to store them away from the login device.
5. **Decide on SSO.** SAML 2.0 or OpenID Connect, inbound; NetSuite can also act as an OIDC
   provider outbound. Setup and permissions in `references/sso-setup.md`. Key behaviour: for a
   role that has SAML or OIDC permission, 2FA is ignored because the identity provider's
   requirement takes precedence. So the identity provider must enforce MFA.
6. **Build the break-glass path** before enforcing anything: at least two administrators with a
   non-SSO route that still works if the identity provider is down (general practice, not an Oracle
   procedure), their 2FA backup codes held in a vault, and the User Access Reset Tool permission
   known to a second person.
7. **Roll out in waves.** Pilot role, then a department, then all. After each wave check the Login
   Audit Trail for failures by role and integration.
8. **Write the recovery runbook** from `references/lockout-recovery.md` and test one lost-phone case
   and one identity-provider-down case in a sandbox.
9. **Document sandbox behaviour.** SAML configuration is not copied to sandboxes or Release
   Preview and must be redone after each refresh. 2FA settings are shared with production, so users
   do not re-enroll in Release Preview. See `netsuite-sandbox-refresh-checklist`.

## Rules
- 2FA applies to the NetSuite UI and mobile apps. Non-UI API access with user credentials is not
  allowed for 2FA roles. SOAP has no 2FA-compatible user credential method.
- A user's 2FA setup is shared across all NetSuite accounts and companies they can access, and a
  device marked trusted for a 2FA role is trusted in all of them.
- A wrong 2FA verification code counts as a Failure in the Login Audit Trail.
- Backup codes: 10 per set, single use, do not expire, an email is sent when one is used, and
  generating a new set invalidates the old set. They cannot be shown again after generation.
- Authenticator apps usually cannot be copied to a new phone: reset 2FA and enroll again. Remove
  trust from lost devices (Settings portlet, Manage Trusted Devices).
- Resetting 2FA for a user is the User Access Reset Tool's Reset 2FA Settings option. Resetting
  needs an Administrator role, and for a user with access to several accounts you must have access
  to all of them to reset a password.
- Moving an integration from token-based authentication to OAuth 2.0 matters beyond 2FA: new TBA
  integrations are blocked from 2027.1 and TBA support for SOAP and others ends later (see
  `references/integration-auth.md`).
- Failed attempts at the identity provider do not appear in NetSuite's Login Audit Trail, only
  the result that reaches NetSuite does.
- IP Address Rules apply to SAML and OIDC logins to the UI but not to SuiteAnalytics Connect.
- Do not give the SAML permission to the only administrator role. Keep one administrator route
  that does not depend on the identity provider.
- Never store a password, token or backup code in a ticket or repository. Name where it is
  stored.

## Output
- The sign-in inventory (people, integrations, emergency accounts) and the change per item.
- The 2FA scope decision with the role list and trusted-device duration.
- The integration migration list: integration, current credential, target, test result.
- SSO settings checklist with the identity provider metadata source (no secrets).
- The recovery runbook with approved owners.
- PASS, FAIL or Not verified for each test, and the list "verify in your account".

## Example
Request: "Security wants 2FA for everyone next month, and we use Okta for the UI."

Answer shape: Okta users with the SAML permission skip NetSuite 2FA, so Okta must enforce MFA;
confirm that in Okta policy. Require 2FA for All Roles then covers anyone who still logs in with a
NetSuite password (administrators, contractors). Login Audit Trail shows two integrations using a
named user's password: one RESTlet client (move to OAuth 2.0 Client Credentials), one SOAP job
(move to token-based authentication, plan OAuth 2.0 REST later). Sandbox test for both, then
production wave plan. Break-glass: two administrators without the SAML permission and with backup
codes in the company vault. Ask: "Enable Require 2FA for All Roles in production on the 15th?" Not
verified: Okta's behaviour when a user has both SAML and a direct NetSuite login role.
