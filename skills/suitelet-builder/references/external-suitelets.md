# External Suitelets (Available Without Login)

Everything here comes from Oracle's Suitelet deployment pages. Items marked "verify in your account" are not stated on those pages.

## What the setting does

Ticking **Available Without Login** on the Suitelet deployment and saving makes an **External URL** appear on the deployment page. People without an active NetSuite session can open that URL.

Oracle's stated uses: one-off online forms (for example a registration form), inbound partner messages such as payment notifications or unsubscribe pages, and a Suitelet hosted on a third-party site that posts to NetSuite. Oracle also states Suitelets are not intended for systems integration use cases, and that such Suitelets do not meet Built for NetSuite standards.

## What changes

- Only some SuiteScript APIs work in an externally available Suitelet. Oracle says that to use every API the Suitelet needs a valid NetSuite session. Which APIs are blocked is not listed on the page used here: test every module you import. (verify in your account)
- No authentication, so any data the Suitelet returns is less secure.
- The deployment must be **Released**. In Testing, the external URL returns a "You are not allowed to go directly to this page" style error.
- The external role **Online Form User** must be selected on the deployment, otherwise visitors get "You do not have privileges to view this page". The role can be missing from the list until the Online Forms feature is enabled (CRM tab), and users may need to log out and in again to see it.
- External redirects (`sendRedirect` to a URL outside NetSuite) are allowed only from Suitelets with this setting on.

## Decision table

| Need | Use |
|---|---|
| Staff page, browser, NetSuite login | Internal Suitelet |
| Public form: enquiry, registration | External Suitelet, strict input handling |
| Another system reads or writes NetSuite data | RESTlet with token or OAuth 2.0 (see `restlet-api-designer`, `netsuite-oauth2-m2m-setup`) |
| Shared secret check on an inbound webhook | External Suitelet that verifies a signature or token before doing anything (verify the payer's webhook scheme) |

## Hardening checklist for an external deployment

1. Write down what an anonymous caller may read and change. If the answer is "read records", stop and reconsider.
2. Accept only the methods you expect. Return 405 style text for the rest.
3. Validate every parameter: type, length, allowed values. Reject, do not repair.
4. Escape every value written into HTML. Never echo a raw parameter.
5. Do not return internal ids, record data, error stacks or script ids to the caller. Log the detail, return a generic message.
6. Add a shared secret, signature or one-time token in the request and compare it before any record work. Keep the secret in API Secrets, not in the script (see `suitescript-api-secrets`).
7. Plan for abuse: repeated posts create repeated records. Check for an existing record (idempotency key or a unique field) before creating.
8. Limit the work done per request. The Suitelet has 1,000 usage units, and anonymous callers can call it many times.
9. Do not run it under a more privileged role than needed. The deployment page shows which role executes it. (verify in your account which roles are offered for external deployments)
10. Use `url.resolveScript` with `returnExternalURL: true` to build the URL. Oracle recommends against hard-coding it and notes each account (production, Release Preview, sandbox) has its own account-specific domain.

## Before enabling it

Ask the user. The change exposes a URL to the public internet. Do it in sandbox first and release it in production only on a clear yes.
