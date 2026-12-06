---
name: suitescript-api-secrets
description: Stores third-party credentials in NetSuite API Secrets (Setup > Company > Preferences > API Secrets, also called Secrets Management) and uses them from SuiteScript 2.x through https.createSecureString placeholders, restricted to named scripts, employees and domains, never in code, script parameters, custom records or logs. Use when someone says "where do I put the API key", "API key in script parameter", "createSecureString", "custsecret", "Basic auth header in SuiteScript", "rotate an integration password", or "secret visible in the execution log".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteScript API Secrets

Integration credentials end up in the worst places: a constant at the top of the script, a free-text script parameter any deployment viewer can read, a custom record, or a `log.debug` line. API Secrets keep the value inside NetSuite, hand scripts only a placeholder, and let you limit which scripts, employees and domains may ever use it. This skill sets that up and writes the call.

## When to use
- A script needs an API key, password, bearer token, client secret or signing key for an outside service.
- Existing code holds a credential in source, a parameter, a record or a log.
- A secret must be rotated, restricted, or moved between accounts.
- The request must build a Basic or Bearer header, or an API key query string, from a secret.

## Workflow
1. **Find where credentials live today.** Search the code and the script records for `Authorization`, `apikey`, `api_key`, `password`, `secret`, `token`, `Bearer`, and for script parameters of type free-form text that hold them. List each place. Do not paste a credential value into chat, a ticket or the repo. If one is exposed, tell the user it needs rotating.
2. **Create the secret.** Setup > Company > Preferences > API Secrets > Create New. Name (not sensitive), ID (NetSuite adds the `custsecret` prefix), Password and Confirm (or load from a file for multi-line values), optional Expiration Warning, Description (not sensitive). The user enters the value. Never ask for it in chat. Administrator can create secrets, anyone else needs a custom role with the Secrets Management permission.
3. **Restrict it on the Restrictions tab.** Clear **Allow For All Scripts** and list the script ids in **Restrict To Scripts**. Clear **Allow For All Domains** and list the exact host in **Restrict To Domains** (SFTP and HTTPS). Set **Owners** and, if only certain employees' runs may use it, **Restrict to Employees**. Leave SuiteApp and test-account options off unless distributing.
4. **Read the full script id.** Open the secret in the list and copy the id as NetSuite shows it. Oracle's samples write `custsecret_myName`, and the placeholder pattern accepts `custsecret` followed by 1 to 89 letters, digits or underscores.
5. **Build a SecureString, never a plain string.** `https.createSecureString({ input: '{custsecret_example_api_key}' })`. The braces make it a placeholder. NetSuite substitutes the value when the request is sent. To add a literal prefix or combine values, use `appendSecureString`, `appendString` and `convertEncoding`. Server scripts only. See `references/patterns.md`.
6. **Send it.** Put the SecureString in a header value, in the URL, or in a body built from SecureStrings, and call `https.get`, `https.post` or `https.request` (see `n-https-outbound-calls`). The plain text is never in script memory, so it cannot be logged by mistake.
7. **Check the restrictions bite.** Run from a script that is not listed and confirm it fails. Run against a host not in Restrict To Domains and confirm it fails. Record both results.
8. **Rotate.** An owner with Edit access (or Full, or Administrator) opens the secret, enters the new value and updates. It can take up to an hour for a new password to take effect, so keep the old credential valid at the provider for at least that long. System Notes on the secret keep the audit trail.
9. **Stop points.** Creating a secret, changing restrictions, rotating, and deploying a script that uses one in production are changes: ask the user first. Test in sandbox.

Starting point: `templates/secret-auth-request.js`.

## Rules
- Only SuiteScript 2.x can use a secret. The modules and methods that accept one: `N/https` `createSecureString` and `createSecretKey`, `N/crypto` `createSecretKey` and `SecretKey.secret`, `N/sftp` `createConnection` (`secret` option), `N/keyControl` `createKey` and `Key.password`, `N/certificateControl` `createCertificate` and `Certificate.password`.
- `SecureString` is a server-script object. Do not plan a client script that uses a secret.
- A secret cannot be concatenated as a plain string. Wrap each part in `createSecureString` and join with `appendSecureString`.
- Secret value limit: 1,000,000 characters. The value cannot be displayed after saving.
- Script ids of deleted local secrets can be reused. Script ids of deleted shared secrets cannot.
- A secret can only be updated in the account where it was created.
- The Name, ID and Description are visible to other users. Keep credentials out of them.
- Restrict To Domains applies to SFTP and HTTPS. To block a secret from being sent anywhere, enter an invalid domain.
- The full-access permission level (Secrets Management, Full) sees and edits every secret. Give it to as few roles as possible. View shows only secrets the user owns.
- Never store a credential in: script source, a script parameter, a custom record, a custom field, a File Cabinet file, or a log line. Script parameters and custom fields are ordinary values readable by whoever can open the deployment or record. (verify in your account for your roles)
- Do not log the SecureString's source text, the response of an auth endpoint, or the Authorization header.
- For user-entered credentials on a form, use `form.addCredentialField`, which stores a GUID reference, not the value, with `restrictToScriptIds`, `restrictToDomains` and `restrictToCurrentUser`. Pass the GUID in `credentials` or inside `createSecureString` braces.
- Oracle's own note: for stronger security than a username and password pair, prefer an OAuth-based authentication API (see `netsuite-oauth2-m2m-setup`).
- SDF: a secret can be represented as `custsecret_<id>.xml` with `<secret scriptid="custsecret_<id>"/>`. It can be imported into a SuiteCloud project only if Available to SuiteApp is ticked. The XML holds no value. Never commit a value.

## Output
1. The list of places credentials were found, with the fix for each. No values.
2. The secret definition: name, id, restrictions (scripts, domains, employees, owners), owner role.
3. The code using `createSecureString` and `appendSecureString`, with the placeholder ids.
4. The rotation steps and the overlap period.
5. The restriction tests and their results.
6. A line for anything not verified.

## Example
Request: "The integration script has the partner's API key in a script parameter, and I saw it in the execution log."

Answer shape: treat the key as exposed and rotate it at the partner. Create `custsecret_example_partner_key` in API Secrets with Restrict To Scripts set to the integration script and Restrict To Domains set to the partner's API host. Replace the parameter and the `log.debug` with a `createSecureString` placeholder in the `X-Api-Key` header. Remove the old parameter value and check System Notes and old logs for copies. Tested from an unlisted script (fails) and an unlisted host (fails) in sandbox.
