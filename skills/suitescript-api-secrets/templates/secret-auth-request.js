/**
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 *
 * Custom module (no @NScriptType): sends an HTTPS request with credentials held in API Secrets.
 * Server scripts only. The plain credential never exists in this code, a parameter or a log line.
 * Load with define(['./example_secret_request'], (api) => { ... }). Adjust the path.
 *
 * Before use, in the account (the user enters the values, never put them in chat or code):
 *   Setup > Company > Preferences > API Secrets > Create New
 *   custsecret_example_user    Restrict To Scripts: the calling script id   Restrict To Domains: api.example.com
 *   custsecret_example_pass    same restrictions
 *   custsecret_example_token   same restrictions (for the bearer variant)
 * Use the ids exactly as the API Secrets list shows them.
 *
 * Creating secrets, changing restrictions and deploying to production need the user's approval.
 */
define(['N/https', 'N/encode', 'N/log'], (https, encode, log) => {

    const BASE_URL = 'https://api.example.com';   // placeholder host. Keep it in a script parameter in real code.

    /** Authorization: Basic base64(user:pass), built entirely from secrets. */
    const basicAuthHeader = () => {
        const pair = https.createSecureString({
            input: '{custsecret_example_user}:{custsecret_example_pass}'
        });
        pair.convertEncoding({
            toEncoding: encode.Encoding.BASE_64,
            fromEncoding: encode.Encoding.UTF_8
        });
        const header = https.createSecureString({ input: 'Basic ' });
        header.appendSecureString({ secureString: pair, keepEncoding: true });
        return header;
    };

    /** Authorization: Bearer <token>, built from one secret. */
    const bearerAuthHeader = () => {
        const token = https.createSecureString({ input: '{custsecret_example_token}' });
        const header = https.createSecureString({ input: 'Bearer ' });
        header.appendSecureString({ secureString: token });
        return header;
    };

    /**
     * Sends a JSON POST. Cost: 10 governance units.
     * Logs the path and status code only. Never logs headers or the request body.
     * @param {string} path      for example '/v1/orders'
     * @param {Object} payload
     * @param {'basic'|'bearer'} scheme
     */
    const postJson = (path, payload, scheme) => {
        const authorization = scheme === 'basic' ? basicAuthHeader() : bearerAuthHeader();
        let response;
        try {
            response = https.post({
                url: BASE_URL + path,
                body: JSON.stringify(payload),
                headers: {
                    'Authorization': authorization,
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                }
            });
        } catch (e) {
            // A secret not allowed for this script or domain fails here. Log the code, not the request.
            log.error('Outbound call failed', JSON.stringify({ path: path, name: e.name, message: e.message }));
            throw e;
        }
        log.audit('Outbound call', JSON.stringify({ path: path, status: response.code }));
        return { code: Number(response.code), body: String(response.body || '') };
    };

    return { postJson };
});
