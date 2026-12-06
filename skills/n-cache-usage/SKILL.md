---
name: n-cache-usage
description: Writes and reviews SuiteScript 2.1 code that uses the N/cache module. Covers the three scopes (PRIVATE, PROTECTED, PUBLIC), TTL rules, loader functions, key and value size limits, governance cost, what is safe to cache, and how to invalidate. Use when a script repeats the same search or file.load on every run, when a cache.get returns null or stale data, when cache.put or a loader fails on size, or when deciding whether N/cache is the right tool.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# N/cache Usage

A Suitelet, RESTlet or portlet reads the same tax table, config record or lookup file on every request, burning governance and time. N/cache keeps a string in server memory for a while. It is not storage: the value can vanish at any moment, it is capped at 500 KB, and a PUBLIC cache is visible to every server script in the account. This skill sets the scope, the TTL and the loader so the cache helps and never becomes a source of wrong answers.

## When to use
- A script calls the same search, `record.load`, `file.load` or external HTTP call on every execution and the data changes rarely.
- `cache.get` returns `null`, returns old data after a change, or the loader runs more often than expected.
- A put or loader hits a size limit.
- Someone proposes N/cache for data that must be exact (balances, inventory counts, permissions).

## Workflow
1. **Decide if the data qualifies.** Cache only data that is read often, changes rarely, can be rebuilt from a source of truth, and is tolerable when a few minutes old. Reference data, mappings, config, parsed lookup files and slow external lookups qualify. Money balances, stock levels, per-user permissions and anything a user just edited do not.
2. **Pick the scope.** `cache.Scope.PRIVATE` (default): only the current script. `PROTECTED`: scripts in the same bundle, or, for a script outside any bundle, all scripts not in any bundle. `PUBLIC`: every server script in the account. Use the narrowest scope that works. Never put per-user or sensitive data in PUBLIC.
3. **Name the cache and keys.** Cache name maximum 1 KB, key maximum 4 KB (4096 bytes). Put a version in the key, for example `tax_rates_v1`, so a deploy can retire old entries (see invalidation below).
4. **Write a loader and use `Cache.get` with it.** Oracle recommends the loader as the primary way to fill the cache. The loader receives `{ key }` and returns the value. A non-string return is passed through `JSON.stringify`, so `get` always gives back a string or `null`: `JSON.parse` it. Do not use `put` as your main path.
5. **Set a TTL.** `ttl` is in seconds, minimum 300, no maximum. It is the longest the value may stay, not a promise. A script must work when `get` runs the loader every time.
6. **Check size before it matters.** Value maximum 500 KB. A loader result larger than that is not documented to fail cleanly (verify in your account). Measure the stringified size in the loader's design, and split big data into several keys, or keep it in a file or custom record.
7. **Plan invalidation.** `Cache.remove({ key })` removes one key. No method that clears a whole cache is listed in the module. Options: remove the key in the User Event of the source record (`afterSubmit`), or bump the version in the key name, or let the TTL expire. Removing in a User Event only clears what that scope can reach (see Rules).
8. **Budget the units.** `getCache` is free. `get` costs 1 unit on a hit and 2 when the loader runs (plus whatever the loader itself costs). `put` and `remove` cost 1 each.
9. **Test the miss path.** Run once cold, once warm, then call `remove` and run again. Log which path ran and the elapsed time. Test in sandbox first.

Use `templates/cache-helper.js` as the starting point.

## Rules
- N/cache is for server scripts only.
- `cache.getCache({ name, scope })` returns the existing cache or creates one. It costs no units. Scope defaults to PRIVATE.
- `Cache.get({ key, loader, ttl })`: `key` required and not null. With no loader and no cached value it returns `null`. The loader may run more than once for the same key.
- `Cache.put({ key, value, ttl })`: non-string values are stringified with `JSON.stringify`. Cached data is not persistent. Oracle suggests the loader pattern instead.
- A cached value may disappear before the TTL ends. Never treat a hit as proof the source is unchanged, and never treat a miss as an error.
- Dates become strings after `JSON.stringify` and `JSON.parse`. Convert them back.
- A PRIVATE cache belongs to one script. A cache named the same in another script is a different cache. Invalidating from a User Event only works if the cache is PUBLIC or PROTECTED with a scope the User Event shares.
- Sandbox and production caches are separate, and a refreshed sandbox starts empty.
- Do not store secrets, tokens or personal data in PUBLIC scope. Any server script in the account can read it.
- Do not cache a failed lookup as an empty value without a short TTL, or one bad run poisons every reader.

## Output
1. The cache-using function or module, with scope, name, key format, TTL and loader stated.
2. The reason the data is safe to cache and the longest stale age the business accepts.
3. The invalidation path.
4. A units estimate for hit and miss paths.
5. A test plan: cold, warm, removed, and size boundary.
6. A line for anything not verified.

## Example
Request: "Our pricing Suitelet runs a saved search for the rate table on every request and times out under load."

Answer shape: the rate table changes weekly, so a 15-minute staleness is acceptable. Use a PROTECTED or PRIVATE cache named `pricing_cache`, key `rate_table_v1`, ttl 900, and a loader that runs the search and returns a plain object. The caller does `JSON.parse(cache.get({ key, loader, ttl }))`. If the stringified table is near 500 KB, split by price level into several keys. A User Event on the rate record calls `remove` for the key so edits show up before the TTL ends, provided the cache scope is reachable from that script. Confirm the unit saving with `getRemainingUsage()` before and after.
