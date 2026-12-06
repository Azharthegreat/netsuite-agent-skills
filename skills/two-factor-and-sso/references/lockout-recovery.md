# Lockout recovery runbook

Every reset below changes a person's access. Confirm who is asking by a route that is not the
sign-in itself (a phone call to a known number, a manager, a video call) before resetting. Attackers
ask help desks to reset 2FA. Record who approved and when.

## Decision table
| Situation | Self-service | Administrator |
|---|---|---|
| Forgot password | Forgot Your Password? on the login page. The emailed link expires after 60 minutes. | User Access Reset Tool, Initiate Password Reset |
| Locked out after repeated wrong passwords | Wait (duration not stated on the Oracle pages read) | User Access Reset Tool, Unlock The User's Access (the option targets users locked out after five consecutive incorrect passwords) |
| Lost or replaced phone, can still log in | Settings portlet, Reset 2FA Settings (password, plus a code or backup code if the device is not trusted), log out, log in, set up again | not needed |
| Lost phone, has a backup code | Use a backup code at the 2FA challenge, then reset 2FA settings and generate a new set | not needed |
| Lost phone, no backup code, cannot log in | none | User Access Reset Tool, Reset 2FA Settings. The user is prompted to enter new settings at the next login to a 2FA role |
| Used all backup codes | Generate ten new ones from the Settings portlet (needs the password and a code) | |
| Suspect the 2FA setup or codes are exposed | Reset 2FA settings, generate new backup codes, remove trust from all devices | Same, then review the Login Audit Trail |
| Forgot security question answers | none | User Access Reset Tool, Clear User's Security Questions |
| New device keeps asking for a code | Normal for untrusted devices. Check Trust this device at login. Duration is set per role | Review Duration of Trusted Device on the Two-Factor Authentication Roles page |
| Passkey lost | Use the password and the authenticator. A 2FA reset still needs the password | Reset 2FA settings if needed |
| SSO user cannot log in | Check the IdP, then role and permission | See below |

## User Access Reset Tool
Setup > Users/Roles > User Management > User Access Reset Tool, in an Administrator role. Enter the
user's email. Options: Initiate Password Reset, Clear User's Security Questions, Unlock The User's
Access, Reset 2FA Settings. Save. Oracle documents one email (the password reset link). For a user with
access to several accounts, you must be an Administrator in all of them to start a password
reset. Share new passwords out of band, never by email or chat, and require a change at next login.
Reset 2FA Settings clears the settings, and the user is asked to set up again at the next 2FA login.
What happens to trusted devices and existing backup codes on an administrator reset is not on the
pages read: remove trust and issue new codes as a precaution (verify).

## Self-service 2FA reset (user)
1. Settings portlet on Home, Reset 2FA Settings.
2. Enter the NetSuite password, plus a verification code or backup code if asked.
3. Reset. NetSuite emails a confirmation that the registered devices can no longer be used.
4. At next login to a 2FA role, a code arrives by email, then the user sets up again and gets new
   backup codes.
If the Reset link is missing from the portlet, the settings were already reset.

## Every administrator is locked out
1. A second administrator uses the User Access Reset Tool. This is why two or more exist.
2. If none can sign in, contact NetSuite Support through the account contact or your Oracle account
   team, and be ready to prove identity. Do not try to bypass by creating accounts elsewhere.
3. Afterwards: add a second administrator, store backup codes in the vault, and test.

## SSO: the identity provider is down or misconfigured
Oracle's SAML pages read do not describe a fallback login or how to recover from a wrong IdP
configuration. Plan from general practice and verify with Support:
1. Keep two administrators on a route that does not use the SAML permission (a role without it, or
   a separate administrator employee record), with 2FA enrolled and codes in the vault.
2. With such an administrator: fix the IdP metadata on Setup > Integration > SAML Single Sign-on,
   or remove the SAML permission from the roles, or disable the feature. Removing SAML access is
   described in Oracle's "Remove SAML Access to NetSuite".
3. Users then need a NetSuite password: use the User Access Reset Tool, Initiate Password Reset.
4. Roles with the SAML permission ignore NetSuite 2FA, so when SAML is removed the users fall back
   under whatever 2FA rules apply to the role.
5. For OIDC, similar: provider settings are on Setup > Integration > Manage Authentication >
   OpenID Connect (OIDC) Single Sign-on, and Oracle documents "Remove OpenID Connect Access to
   NetSuite" (not read).

## Integration lockouts
| Symptom | Cause | Fix |
|---|---|---|
| RESTlet or SuiteAnalytics Connect login fails after a role became 2FA required | User credentials with a 2FA role | Move to OAuth 2.0 (see `integration-auth.md`) |
| SOAP job fails after 2FA for all roles | User credentials | Move to TBA with its own role |
| Many failures then a lockout of the integration's user | Wrong or rotated secret retried in a loop | Stop the job, unlock the user, fix the credential, add backoff |
| Token failures in a refreshed sandbox | Tokens and authorizations not copied | Recreate them |
| InvalidTimestamp or NonceUsed | Clock drift or replayed nonce | Fix the client (see `login-audit-investigation`) |

## After any recovery
1. Check the Login Audit Trail for the window around the lockout.
2. Remove trust from old devices and generate new backup codes.
3. Update the runbook with what was missing.
4. If the cause was suspected compromise, follow `login-audit-investigation` response steps.
