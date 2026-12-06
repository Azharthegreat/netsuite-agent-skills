# Response playbook

Every action here changes the account or a person's access. Name the action, the target and
the effect, and wait for the user's yes. Contain first, reset second, investigate third, unless the
user decides otherwise. Run in a sandbox first only for scripts and searches, not for containment:
containment happens where the problem is.

## Decision table
| Finding | Contain | Then |
|---|---|---|
| One user locked out, no other signs | Unlock with the User Access Reset Tool | Tell the user. Watch the trail for the next day. |
| Many users, one IP, Status Failure | Consider an IP Address Rule for the roles or company (see below) | Raise with security. Ask if the address is a known egress or a partner. |
| One user, failures then a success from a new IP | Reset password and 2FA settings, revoke the user's tokens, end exposure | Review session activity and system notes. Ask the user. |
| Unknown token application or token | Revoke the token, disable the integration record if it is unknown | Find who created it (system notes on the integration, the token list). |
| Leaver or lost device | Clear Give Access on the employee, revoke tokens, revoke OAuth 2.0 authorizations | Reassign scripts and saved searches owned by the user. |
| Integration failing with Detail names | Not a security event if the cause is a clock, scope or expired token | Fix per `detail-messages.md`. |

## Actions and where they live (Oracle Help Center paths)
| Action | Path or method | Notes |
|---|---|---|
| Unlock a user | Setup > Users/Roles > User Management > User Access Reset Tool, enter the email, check Unlock The User's Access, Save | For a user locked after five consecutive wrong passwords. Done in an Administrator role. |
| Reset a password | Same tool, Initiate Password Reset (emails a reset link). Or manually on the entity record. | Do not send passwords by email or chat. Reset links from "Forgot Your Password?" expire after 60 minutes. You must have access to all accounts the user can reach. |
| Reset 2FA settings | Same tool, Reset 2FA Settings | The user sets up 2FA again at the next login to a role that requires it. Their setup is shared across accounts. |
| Clear security questions | Same tool, Clear User's Security Questions | The user is prompted for new ones. |
| Revoke a TBA token | Setup > Users/Roles > User Management > Access Tokens, Edit, Revoke | Revoked tokens are permanently inactive, cannot be edited, and stay listed for audit. The Inactive checkbox is different (reversible). Deleting a TBA application revokes all its tokens. Removing roles from a user does not deactivate tokens but they cannot log in without the roles. Deleting a user deletes the tokens. |
| Revoke OAuth 2.0 authorizations | Setup > Users/Roles > OAuth 2.0 Authorized Applications, open the entry from the Created column, Revoke | Invalidates its tokens, keeps the record for audit, the user must consent again and a new record is created. Needs the OAuth 2.0 Authorized Applications Management permission to see all. |
| Revoke by API | Issue Token and Revoke Token REST services | Users cannot revoke other users' tokens through the endpoint. |
| Disable an integration | Setup > Integration > Manage Integrations, set State to disabled | Check what depends on it first: it stops that integration for everyone. |
| Stop a user's access | Employee record, Access subtab, clear Give Access | Does not delete data or tokens. |
| Restrict by IP | Enable IP Address Rules (Setup > Company > Enable Features, Company subtab, Access section), then company and individual rules | Applies to UI, SOAP web services, SAML and OIDC logins, not SuiteAnalytics Connect. IPv4 and public addresses only. Oracle says 2FA is the preferred alternative. Keep a role without IP restrictions as a fallback, so you cannot lock yourself out. |
| Require 2FA for more roles | Setup > Users/Roles > Two-Factor Authentication Roles | See `two-factor-and-sso`. |
| Narrow a role | Setup > Users/Roles > Manage Roles, remove the permission | See `netsuite-role-permission-audit`. |

## Not verified
- A way to terminate a live session from the UI. No Oracle page was read for it: check with
  Support or in your account before promising it. Resetting the password is the usual way to end
  access, and an IP rule or Give Access change stops new logins.
- The exact length of the automatic lockout (Reported as 30 minutes in Oracle Community posts)
  and whether administrators are emailed on lockout (Reported).
- Whether revoking a token ends a request in flight.

## After containment
1. Export the trail window and the system notes before anything else changes them.
2. List every record, file and setting changed by the user or token in the window.
3. Check integrations the user or token served, and re-issue credentials with the least role.
4. Review who else holds the same role or token owner role.
5. Report as your policy requires. If personal data may have been accessed, involve security and
   legal: do not decide that alone.
6. Add a monitoring search so the next occurrence is seen (ask first).
