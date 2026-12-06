---
name: login-audit-investigation
description: Investigate NetSuite sign-in activity with the Login Audit Trail: failed logins, odd IP addresses, roles and hours, locked users, token and OAuth 2.0 integration logins, and what to restrict or revoke when activity looks suspicious. Use when someone says "who logged in", "login audit trail", "failed login attempts", "user is locked out", "suspicious login", "unknown IP in NetSuite", "integration keeps failing to authenticate", "invalid login attempt", or "revoke a token".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Login Audit Trail investigation

A user reports they were locked out, an administrator sees an email about repeated failed
logins, or a security review asks "who signed in from outside the country last month". NetSuite
records sign-ins in the Login Audit Trail, a specialised search. It answers who, when, from which
IP address, with which role and how it ended. It does not say what the person did afterwards
(that is system notes and script logs), and it only stores the IP at the start of a session.

## When to use
- Failed login spikes, repeated lockouts, or a user denying activity under their name.
- An integration gets "Invalid login attempt" and the cause is unknown.
- A leaver, a lost laptop or a leaked token needs a check of what was used and when.
- A periodic access review wants a list of logins by role, IP and token application.

## Workflow
Reading the trail is safe. Resetting a password, unlocking, revoking a token, disabling an
integration, restricting a role or turning off a user are changes: state the exact action and
the user it affects, and wait for the user's yes. Do not run them on a hunch.

1. **State the question.** One user, one IP, one integration, or one time window. Write the
   window in the account's time zone.
2. **Open the trail.** Setup > Users/Roles > View Login Audit Trail. Simple search filters: User,
   Role, Date Range, Email Address, IP Address, User Agent, Request URI, Status (Success, Failure
   or Either), Security Challenge, Token-based Application Name, Token-based Access Token Name.
   Needs the View Login Audit Trail permission: Administrator has it by default and it can be added
   to other roles.
3. **Go to advanced search** (Use Advanced Search box) when you need columns or grouping. Results
   columns Oracle lists: Date, Email Address, IP Address, Request URI, Role, Security Challenge,
   Status, User, User Agent, and for token and OAuth logins Detail, Token-based Access Token Name and
   Token-based Application Name. Add Detail whenever Status is Failure. Recipes in
   `references/search-recipes.md`.
4. **Read the failures.** A wrong two-factor code is a Failure. The Detail column carries the
   reason for SOAP, TBA, OAuth 2.0 and OIDC logins (names in `references/detail-messages.md`).
   Plain password failures in the UI may show nothing in Detail (Reported in Oracle Community
   posts): do not treat an empty Detail as "no reason".
5. **Build the picture.** Group by user, by IP, by hour and by role. The patterns in
   `references/search-recipes.md` separate a forgotten password from guessing: many users from one
   IP, one user from many IPs, failures then a success, logins at hours the person never works,
   roles the person never uses, a token application name nobody recognises.
6. **Check what happened after.** Drilling into a login entry lists the transactions that user
   completed in that session. For changes, use system notes (see `system-notes-audit-queries`).
   For password changes, the system notes on the entity record log who changed it, when, and the
   type (for example user change, reset, expired, admin set).
7. **Decide the response** with `references/response-playbook.md`: unlock, reset, revoke,
   restrict, disable. Order matters: contain first (revoke tokens, disable the integration or the
   user), then reset credentials, then investigate.
8. **Record it.** Case note with the window, the filters, the counts, the decision and who
   approved it. Export the evidence now: the trail's retention is not stated on the Oracle pages
   read, so do not assume old entries stay.

## Rules
- The trail captures the IP address at the start of each session only. A VPN opened mid-session
  is invisible, and a VPN already open shows the VPN's address. Oracle does not support
  split-tunnel VPNs for controlling user access.
- One email can map to several users, so filtering by Email Address and by User can return
  different sets (customer center roles in particular).
- Sessions that end by timeout have no logout entry. Logout entries (Detail values
  ExplicitLogout, RoleSwitchLogout, SAMLIdPInitiatedLogout) are in the same list: remove them
  when counting successful logins.
- A role switch, including into another account, ends the session and creates a logout entry.
  Do not read each role switch as a new sign-in from elsewhere.
- Lockout: Oracle's User Access Reset Tool unlocks a user who is locked out after five
  consecutive incorrect password attempts. The lock duration is not stated on the Oracle pages read
  (Oracle Community posts say 30 minutes: Reported, verify in your account).
- Tokens and authorizations from production are not copied into sandboxes and Release Preview. A
  token failure in a sandbox right after a refresh is expected, not an attack.
- SSO users log in at the identity provider. Failed attempts there are not in NetSuite's trail,
  only the result that reaches NetSuite is.
- IP and email data is personal data. Share the minimum, do not paste exports into public
  tools or tickets with wide audiences, and follow the company's policy for employee monitoring
  (ask HR or legal if unsure). Mask in the case note what the reader does not need.
- Never put a token, secret or password in the case note. Name the token (its Token-based Access
  Token Name) instead.
- A saved search on the trail can have audiences and emailed results (Oracle's overview).
  Whether a scheduled email works for this search type was not confirmed: verify in your account.

## Output
- The question, the window, the filters used (so someone can repeat the search).
- Counts and a short table: user, role, IP, status, first and last time, token application.
- A verdict with confidence: expected, misconfiguration, or suspicious, and what would change it.
- The recommended actions in order, each marked "needs approval".
- Exported evidence location (a private folder, not a ticket attachment with wide access).

## Example
Request: "Finance says one of their users was locked out three times this week and we got a failed login
email at 3 a.m."

Answer shape: advanced search, Status Failure, last 7 days, columns User, Role, IP Address, User
Agent, Request URI, Date, Detail. Result: 41 failures for that user from two IP addresses, 38 of
them at night from one address that appears for no other user in the past month, then one success
from the same address at 03:12. Verdict: suspicious, medium confidence (IP seen only once, no
geolocation available in NetSuite). Proposed, needs approval: reset password and 2FA settings with
the User Access Reset Tool, revoke the user's Access Tokens after checking which integrations use them,
list what the user did at 03:12 from the session drill-down and system notes, tell the user to check
their own device. Not verified: whether the address belongs to the user's mobile carrier.
