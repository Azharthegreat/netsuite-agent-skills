---
name: token-based-auth-setup
description: Set up and debug NetSuite Token-Based Authentication (TBA) for REST web services, RESTlets and SOAP: enabling the feature, the integration record, role permissions (Log in using Access Tokens, User Access Tokens, Access Token Management), creating tokens, the OAuth 1.0a HMAC-SHA256 signature and Authorization header (realm is the account id), the usual INVALID_LOGIN_ATTEMPT causes, and when to choose OAuth 2.0 M2M instead. Use when someone says "TBA", "token based authentication", "consumer key and token secret", "oauth_signature", "INVALID_LOGIN_ATTEMPT", "INVALID_LOGIN", "sandbox refresh broke my token" or "TBA end of support".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Token-Based Authentication (TBA) setup

TBA has four credentials (consumer key, consumer secret, token id, token secret), a signature built by hand, and one
error, `INVALID_LOGIN_ATTEMPT`, for most mistakes. It also has a date: from NetSuite 2027.1 no new TBA integrations can be
created, and support for existing ones is tentatively set to end in 2028.2. This skill sets TBA up correctly for the
cases that still need it, shows the signature, lists the failure causes in the order to check them, and says when to
use OAuth 2.0 instead.

## When to use
- An existing integration, or a SOAP integration, needs TBA set up, rotated or repaired.
- A request returns `INVALID_LOGIN_ATTEMPT`, `INVALID_LOGIN` or 401 with a signed header.
- Tokens stopped working after a sandbox refresh or a role change.
- Deciding between TBA and OAuth 2.0 for a new integration.

Not for: OAuth 2.0 client credentials (use `netsuite-oauth2-m2m-setup`), REST request shapes (`suitetalk-rest-record-api`),
moving SOAP to REST (`soap-to-rest-migration`).

## Decide first: TBA or OAuth 2.0 M2M
- New REST web services or RESTlet integration: use OAuth 2.0 (`netsuite-oauth2-m2m-setup`). Oracle says all new
  integrations should, and from 2027.1 new TBA integrations cannot be built. Check which release your account is on.
- SOAP web services: TBA is the supported method, and SOAP itself ends in 2028.2, so do not start new SOAP work
  (`soap-to-rest-migration`).
- Existing TBA integration: it keeps working until Oracle ends support. Plan the move. A third-party connector may
  need a vendor update to OAuth 2.0.
- TBA means two long-lived secrets in your integration. OAuth 2.0 M2M means a private key you generate, a certificate
  that expires within two years, and one-hour access tokens.

## Workflow
Every step below that changes a NetSuite account is done by the user or needs the user's approval. Do it in a sandbox
first. Never ask for, display or store a consumer secret or token secret.

1. **Enable the feature.** Setup > Company > Enable Features, SuiteCloud subtab. Under SuiteScript tick Client SuiteScript
   and Server SuiteScript (both are needed for RESTlets). Under Manage Authentication tick Token-based Authentication.
   Accept the SuiteCloud terms ("I Agree") and Save. A Manage Access Tokens link then appears in the Settings portlet.
2. **Prepare the role.** Setup > Users/Roles > Manage Roles, Permissions subtab, Setup. For the integration's role add
   Log in using Access Tokens. For REST web services also add REST Web Services (Full) and SuiteAnalytics Workbook
   (Edit). Use a dedicated least-privilege role, not Administrator. Assign the role to a dedicated user.
   - User Access Tokens: lets a user create and revoke their own tokens and log in with them. That user does not also need
     Log in using Access Tokens.
   - Access Token Management: lets an admin create and manage tokens for others (not for Administrator-role users). It
     cannot be used to log in, and cannot create tokens for itself unless the user is an administrator.
   - A role marked Web Services Only does not work with RESTlets.
3. **Create the integration record.** Setup > Integration > Manage Integrations > New. Name, State Enabled. On the
   Authentication subtab keep Token-based Authentication ticked, tick TBA: Authorization Flow or TBA: IssueToken Endpoint
   only if you really build those flows, and clear User Credentials. Save and copy the Consumer Key and Consumer Secret
   from the confirmation page at once. They are displayed only once and do not expire.
4. **Create the token.** Setup > Users/Roles > Access Tokens > New (or Manage Access Tokens in the Settings portlet):
   choose the integration record, the user and the role, save, and copy the Token ID and Token Secret. Store all four
   values in a secret store, not in the repository. (path and one-time display of the token: verify in your account)
5. **Sign the request.** Use the template `templates/tba_signer.py` or a maintained OAuth 1.0 library configured for
   HMAC-SHA256. Details in `references/oauth1-signature.md`.
6. **Test with a read** against a sandbox: for example `GET .../services/rest/record/v1/customer?limit=1`. Then one write,
   only after the user approves it.
7. **If it fails,** open the Login Audit Trail for the user and read the Detail column before changing anything
   (path: verify in your account), then walk `references/errors-and-fixes.md` top to bottom.
8. **Write down the follow-ups:** tokens are not copied to sandbox or Release Preview accounts, and a sandbox refresh
   requires new tokens. Calendar the migration to OAuth 2.0.

## Rules
- Signature method is `HMAC-SHA256`, with a hyphen, for RESTlets and REST web services. HMAC-SHA1 support ended in 2023.1.
- The `realm` in the Authorization header is the NetSuite account id. For REST web services and RESTlets it is not
  part of the signature base string. For SOAP it is.
- The signing key is `rawurlencode(consumerSecret) + "&" + rawurlencode(tokenSecret)`. The signature is the Base64 of
  the HMAC, then rawurlencoded inside the header. Every header parameter is rawurlencoded.
- The base string is the uppercase HTTP method, the percent-encoded URL without its query string, and the percent-encoded,
  sorted parameter string of the query parameters plus the `oauth_*` parameters (not `oauth_signature`, not `realm`).
- Use a fresh `oauth_nonce` and a seconds-based `oauth_timestamp` for every request. Keep the machine clock on NTP.
- One integration record per application. One token per user, role and integration combination you need to revoke
  separately. Revoke tokens of people who leave.
- Existing integrations may continue to be edited until SOAP is removed. From 2027.1 you cannot create a new TBA
  integration. Do not plan one.
- Never write secrets into SKILL output, logs, chat or commits. Show header shapes with placeholders only.

## Output
- The decision (TBA or OAuth 2.0) with the reason and the release date caveat.
- The setup checklist with the user's role and integration names filled in, secrets as placeholders.
- The signature code from the template, reading secrets from environment variables or a secret store.
- A triage list for the error seen, from `references/errors-and-fixes.md`.
- A list of items marked "verify in your account".

## Example
Request: "Our sandbox REST calls return INVALID_LOGIN_ATTEMPT since Monday's refresh."

Answer shape: the refresh did not copy tokens, so the old token id is gone. Ask the user to create a new token for the same
integration, user and role in the sandbox (the consumer key and secret live on the integration record and may also need
checking). Confirm the realm matches the sandbox account id, the host is the hyphenated lowercase form, and the role still
has Log in using Access Tokens. Then a signed `GET ...?limit=1`. Not verified: whether the integration record survived
the refresh in your sandbox. Add a line to move this integration to OAuth 2.0 before 2027.1 if it is new.
