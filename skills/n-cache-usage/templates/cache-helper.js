/**
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 *
 * Custom module (no @NScriptType): small helpers around N/cache for JSON values.
 * Load it from a Suitelet, RESTlet, portlet or User Event with
 *   define(['./example_cache_helper'], (cacheHelper) => { ... })
 * Adjust the path to where you store the file.
 *
 * Limits (Oracle, N/cache pages): name 1 KB, key 4 KB, value 500 KB, ttl minimum 300 seconds.
 * Units: getCache 0, get 1 (hit) or 2 (loader used), put 1, remove 1.
 * Server scripts only.
 */
define(['N/cache', 'N/log'], (cache, log) => {

    const MIN_TTL_SECONDS = 300;
    const MAX_VALUE_BYTES = 500 * 1024;

    const toScope = (name) => cache.Scope[name || 'PRIVATE'] || cache.Scope.PRIVATE;

    /** UTF-8 byte length of a string. */
    const byteLength = (text) => unescape(encodeURIComponent(text)).length;

    /**
     * Returns the parsed JSON value for a key. On a miss, runs `build` and caches the result.
     * The loader path lets NetSuite store the value. `build` receives { key } and returns
     * a plain object or array. Objects are stringified by N/cache.
     *
     * @param {Object} o
     * @param {string} o.name      cache name
     * @param {string} o.key       cache key, include a version such as rates_v1
     * @param {Function} o.build   function({ key }) that returns the value to cache
     * @param {number} [o.ttl]     seconds, 300 or more. Default 900
     * @param {string} [o.scope]   'PRIVATE' (default), 'PROTECTED' or 'PUBLIC'
     * @returns {*} parsed value, or null if the loader returned nothing
     */
    const getJson = (o) => {
        const ttl = Math.max(MIN_TTL_SECONDS, Number(o.ttl) || 900);
        const store = cache.getCache({ name: o.name, scope: toScope(o.scope) });
        const raw = store.get({ key: o.key, loader: o.build, ttl: ttl });
        return raw ? JSON.parse(raw) : null;
    };

    /**
     * Same result as getJson, but checks the stringified size before storing, so an oversized
     * value is skipped (and logged) instead of relying on undocumented failure behaviour.
     * Costs 1 unit for the get and 1 for the put on a miss.
     */
    const getJsonGuarded = (o) => {
        const ttl = Math.max(MIN_TTL_SECONDS, Number(o.ttl) || 900);
        const store = cache.getCache({ name: o.name, scope: toScope(o.scope) });
        const hit = store.get({ key: o.key });
        if (hit) {
            return JSON.parse(hit);
        }
        const value = o.build({ key: o.key });
        const text = JSON.stringify(value);
        if (text === undefined) {
            return null;
        }
        if (byteLength(text) > MAX_VALUE_BYTES) {
            log.audit('cache skipped', 'Value for ' + o.key + ' is over ' + MAX_VALUE_BYTES + ' bytes. Split it or store it elsewhere.');
            return value;
        }
        store.put({ key: o.key, value: text, ttl: ttl });
        return value;
    };

    /** Removes one key. Use from the User Event of the source record. Costs 1 unit. */
    const invalidate = (o) => {
        const store = cache.getCache({ name: o.name, scope: toScope(o.scope) });
        store.remove({ key: o.key });
    };

    return { getJson, getJsonGuarded, invalidate };
});
