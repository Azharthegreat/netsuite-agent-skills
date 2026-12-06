/**
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 *
 * Custom module (no @NScriptType): a guarded wrapper around N/https for SERVER scripts.
 * Load with define(['./example_https_client'], (client) => { ... }). Adjust the path.
 *
 * Why server only: SecureString and API Secrets are server-side. Do not put keys in client scripts.
 * Cost: 10 governance units per attempt.
 * Call external endpoints from afterSubmit, Map/Reduce map, or scheduled scripts, not beforeSubmit.
 * Hosts and secret ids below are placeholders. Test against the provider's test endpoint in sandbox.
 */
define(['N/https', 'N/log'], (https, log) => {

    const RETRYABLE_STATUS = [429, 500, 502, 503, 504];
    const MAX_ATTEMPTS = 3;          // each attempt costs 10 units
    const MAX_WAIT_MS = 5000;        // cap on any blocking wait
    const SENSITIVE = /auth|key|token|secret|cookie|password/i;

    /** Blocking wait. NetSuite server scripts have no sleep. Keep it short, or skip it. */
    const pause = (ms) => {
        const end = Date.now() + Math.min(ms, MAX_WAIT_MS);
        while (Date.now() < end) { /* wait */ }
    };

    /** Header names only, with sensitive values hidden. Safe to log. */
    const describeHeaders = (headers) => {
        const out = {};
        Object.keys(headers || {}).forEach((k) => {
            out[k] = SENSITIVE.test(k) ? '[hidden]' : String(headers[k]);
        });
        return out;
    };

    /** Host and path only: drops the query string, which often carries keys. */
    const safeUrl = (url) => {
        const s = String(url);
        const q = s.indexOf('?');
        return q === -1 ? s : s.substring(0, q) + '?[hidden]';
    };

    const backoffMs = (attempt) => {
        const base = 1000 * Math.pow(2, attempt - 1);       // 1s, 2s, 4s
        return base + Math.floor(Math.random() * 250);       // small jitter
    };

    /** Reads Retry-After in seconds (the numeric form only). Returns ms or 0. */
    const retryAfterMs = (response) => {
        const raw = response && response.headers ? response.headers['Retry-After'] || response.headers['retry-after'] : '';
        const n = Number(raw);
        return n > 0 ? n * 1000 : 0;
    };

    /**
     * Sends one request with bounded retries.
     * @param {Object} o
     * @param {string} o.method        'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH'
     * @param {string|https.SecureString} o.url
     * @param {Object} [o.headers]     values may be https.SecureString (see suitescript-api-secrets)
     * @param {string|Object} [o.body] string for JSON, object only for form-urlencoded
     * @param {boolean} [o.idempotent] true for GET/PUT/DELETE, or a POST carrying an idempotency key
     * @returns {{ok:boolean, code:number, body:string, attempts:number, error:string}}
     */
    const send = (o) => {
        const method = String(o.method || 'GET').toUpperCase();
        const idempotent = o.idempotent === true || ['GET', 'PUT', 'DELETE'].indexOf(method) !== -1;
        const attemptsAllowed = idempotent ? MAX_ATTEMPTS : 1;
        let last = { ok: false, code: 0, body: '', attempts: 0, error: '' };

        for (let attempt = 1; attempt <= attemptsAllowed; attempt++) {
            const started = Date.now();
            let waitMs = 0;
            try {
                const response = https.request({
                    method: method,
                    url: o.url,
                    headers: o.headers,
                    body: o.body
                });
                const code = Number(response.code);
                last = { ok: code >= 200 && code < 300, code: code, body: String(response.body || ''), attempts: attempt, error: '' };
                log.audit('https', JSON.stringify({
                    method: method, url: typeof o.url === 'string' ? safeUrl(o.url) : '[secure]',
                    status: code, attempt: attempt, ms: Date.now() - started
                }));
                if (last.ok) { return last; }
                if (RETRYABLE_STATUS.indexOf(code) === -1) { return last; }   // 4xx other than 429: do not retry
                waitMs = retryAfterMs(response) || backoffMs(attempt);
            } catch (e) {
                // Timeouts, certificate and URL errors arrive here. Log the code, never the headers.
                last = { ok: false, code: 0, body: '', attempts: attempt, error: e.name + ': ' + e.message };
                log.error('https error', JSON.stringify({
                    method: method, url: typeof o.url === 'string' ? safeUrl(o.url) : '[secure]',
                    name: e.name, attempt: attempt, ms: Date.now() - started,
                    headers: describeHeaders(o.headers)
                }));
                if (e.name !== 'SSS_REQUEST_TIME_EXCEEDED') { return last; } // cert, URL and argument errors do not heal
                waitMs = backoffMs(attempt);
            }
            if (attempt < attemptsAllowed) { pause(waitMs); }
        }
        return last;
    };

    /** Parses JSON safely. Returns null when the body is not JSON. */
    const parseJson = (text) => {
        try { return JSON.parse(text); } catch (e) { return null; }
    };

    return { send, parseJson, describeHeaders, safeUrl };
});
