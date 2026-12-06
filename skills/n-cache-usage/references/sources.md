# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4642573343.html : N/cache Module (purpose, scope levels, member list: getCache, Cache.get, Cache.put, Cache.remove)
- section_4655722738.html : cache.Scope (PRIVATE default, PROTECTED bundle rule, PUBLIC)
- section_4642627983.html : cache.getCache(options) (name max 1 KB, default scope PRIVATE, no governance)
- section_4642661440.html : Cache.get(options) (loader, ttl, key 4 KB, value 500 KB, ttl minimum 300, units 1 or 2, loader may run more than once)
- section_4642661313.html : Cache.put(options) (stringify, limits, 1 unit, not persistent)
- section_4642660820.html : Cache.remove(options) (key, 1 unit)
- article_0110070545.html : Retrieve Name of a City Based on a ZIP Code Using Cache and a Custom Loader Function (loader pattern, purge by remove)
- section_157072844224.html : SuiteScript 2.1 API Governance (cache rows)

## Not verified

- What happens when a loader result or a `put` value is larger than 500 KB. The pages state the limit and no error code.
- Whether the key or value limits count bytes or characters for non-ASCII text. The key limit is stated in bytes, the value limit as 500 KB. Test with your data.
- Whether a PROTECTED cache is shared between a bundle and the same code installed outside a bundle. Follow Oracle's wording and test.
- The exact error names thrown by `put` and `get` on invalid arguments. Oracle's pages list none.
- Eviction behaviour under memory pressure. Oracle says a value is not guaranteed to last the full TTL and gives no further rules.
- Whether any method clears a whole cache. None is listed in the module member table. Community posts say there is none.
