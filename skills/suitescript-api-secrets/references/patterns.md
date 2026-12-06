# Secret usage patterns

All patterns are server scripts. Ids are placeholders. Create the secrets first, and allow your script on each one.

## Placeholder syntax

`https.createSecureString({ input })` accepts a GUID in braces, a custom secret in braces, or payment plug-in tokens. A custom secret is written `{custsecret...}`, where after `custsecret` come 1 to 89 letters, digits or underscores. Oracle's concatenation page writes an upper-case example (`{CUSTSECRET_SOME_INTEGRATION}`) while the method page and the Basic auth sample use lower case. Use the lower-case id exactly as the API Secrets list shows it. (verify in your account)

## 1. Basic authentication header

From Oracle's "Create an Authentication Header Using a Secure String". Two secrets, one for the user name and one for the password.

```javascript
const pair = https.createSecureString({
    input: '{custsecret_example_user}:{custsecret_example_pass}'
});
pair.convertEncoding({
    toEncoding: encode.Encoding.BASE_64,   // N/encode
    fromEncoding: encode.Encoding.UTF_8
});
const header = https.createSecureString({ input: 'Basic ' });
header.appendSecureString({ secureString: pair, keepEncoding: true });

const response = https.get({
    url: 'https://api.example.com/v1/ping',
    headers: { Authorization: header }
});
```

## 2. Bearer token

The token is the secret. Add the literal prefix with `appendSecureString`.

```javascript
const token = https.createSecureString({ input: '{custsecret_example_token}' });
const header = https.createSecureString({ input: 'Bearer ' });
header.appendSecureString({ secureString: token });
```

## 3. API key in the query string

Oracle's concatenation sample.

```javascript
const base = https.createSecureString({ input: 'https://api.example.com/v1/items?apikey=' });
const key = https.createSecureString({ input: '{custsecret_example_api_key}' });
const url = base.appendSecureString({ secureString: key });
https.get({ url: url });   // url accepts a string or an https.SecureString
```

A key in the URL can show up in the provider's logs. Prefer a header when the provider allows it.

## 4. SFTP

From Oracle's code sample: the secret is named in the `secret` option and the script never holds the password. `hostKey` is required on `sftp.createConnection` (the server's trusted host key, for example from `ssh-keyscan`), so the call fails without it.

```javascript
const hostKey = 'AAAAB3NzaC1yc2EAAAADAQABAAABAQEXAMPLE';   // placeholder: the server's host key, keep it in a script parameter
const connection = sftp.createConnection({
    username: 'example_user',
    secret: 'custsecret_example_sftp',
    url: 'sftp.example.com',
    port: 22,
    directory: 'outbound',
    hostKey: hostKey   // required
});
```

## 5. Signing keys and certificates

`crypto.createSecretKey`, `https.createSecretKey`, `keyControl.createKey` and `certificateControl.createCertificate` accept a secret's script id. Read each method's page for its option names before use. (verify in your account)

## SecureString methods (names from Oracle's N/https page)

`appendSecureString(options)`, `appendString(options)`, `convertEncoding(options)`, `hash(options)`, `hmac(options)`, `replaceString(options)`. None of them returns the plain value. Options for `appendSecureString` (`secureString`, `keepEncoding`) and `convertEncoding` (`toEncoding`, `fromEncoding`) are shown in Oracle's samples. Options for `hash`, `hmac` and `replaceString` were not read. (verify in your account)

## Credential field (user-entered password) versus API Secret

| | API Secret | Credential field |
|---|---|---|
| Who sets the value | An admin or owner in Setup | An end user typing into a form |
| Script receives | A placeholder `{custsecret_...}` | A GUID in `request.parameters` |
| Restrictions | Scripts, domains, employees, owners | `restrictToScriptIds`, `restrictToDomains`, `restrictToCurrentUser` |
| Use when | One integration credential for the company | Each user supplies their own credential |

## What to check after writing

- No credential literal in the file, the parameters or the logs.
- The SecureString is passed straight to the request, never turned back into a string.
- Restrict To Scripts lists this script and nothing broad.
- Restrict To Domains lists the one host the request goes to.
- A failure path logs the provider's status code only.
