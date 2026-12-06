# N/cache limits and patterns

From Oracle's N/cache pages (see sources.md).

## Limits and costs

| Item | Value | Source topic |
|---|---|---|
| Cache name | max 1 KB | cache.getCache(options) |
| Key | max 4 KB (4096 bytes) | Cache.get, Cache.put |
| Value | max 500 KB | Cache.get, Cache.put |
| TTL | seconds, minimum 300, no maximum | Cache.get, Cache.put |
| `cache.getCache` | no usage units | cache.getCache, governance table |
| `Cache.get` | 1 unit on a hit, 2 when the loader is used | Cache.get, governance table |
| `Cache.put` | 1 unit | Cache.put, governance table |
| `Cache.remove` | 1 unit | Cache.remove, governance table |
| Script types | server scripts only | all pages |

## Scope table

| Scope | Visible to | Typical use |
|---|---|---|
| `PRIVATE` (default) | the current script only | per-script lookup tables, parsed files |
| `PROTECTED` | scripts in the same bundle. A script outside any bundle shares with all scripts not in any bundle | values shared by the scripts of one SuiteApp |
| `PUBLIC` | all server scripts in the account | one value several unrelated scripts read, with no sensitive data |

## Pattern: loader with JSON

```javascript
const getRates = () => {
    const c = cache.getCache({ name: 'pricing_cache', scope: cache.Scope.PRIVATE });
    const raw = c.get({ key: 'rate_table_v1', loader: loadRates, ttl: 900 });
    return raw ? JSON.parse(raw) : {};
};
const loadRates = (ctx) => {          // ctx.key is the key being loaded
    const rates = {};
    // ...run the search, fill rates...
    return rates;                      // objects are stringified for you
};
```

## Pattern: invalidate from a User Event

```javascript
// afterSubmit of the source record
const c = cache.getCache({ name: 'pricing_cache', scope: cache.Scope.PUBLIC });
c.remove({ key: 'rate_table_v1' });
```

This only reaches the same cache if both scripts use the same name and a scope they share. A PRIVATE cache in the reading script cannot be cleared from the User Event.

## Pattern: versioned keys

When the shape of the cached object changes in a deploy, change `rate_table_v1` to `rate_table_v2`. Old entries expire by TTL. No flush is needed.

## Pattern: split a large value

Stringify, and if the string is too big, store pieces under `key_0`, `key_1` and an index key holding the piece count. Read the index first. If any piece is `null`, treat the whole value as a miss.

## Failure reading guide

| Symptom | Likely cause |
|---|---|
| `get` returns `null` every time | no loader passed, scope differs between writer and reader, name differs by case or spacing, or the value was evicted |
| Old data after an edit | TTL still running and nothing called `remove`, or `remove` ran against a different scope or name |
| Loader runs on every call | value over the size limit or the cache is evicting, or TTL is very short. Log the key and time inside the loader |
| Parsed object has strings where dates were | `JSON.stringify` turned dates into strings. Convert after `JSON.parse` |
| One user sees another user's data | per-user data in a shared key or a PUBLIC cache. Put the user id in the key or do not cache it |
