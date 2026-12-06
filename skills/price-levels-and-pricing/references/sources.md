# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_N2181607.html : Using Multiple Pricing (Multiple Prices feature, steps, basic price fallback)
- section_N2181938.html : Creating Price Levels (Markup/Discount %, Update Existing Prices, Online Price Level, 1,000 limit)
- section_N2182485.html : Setting Up Price Levels for Customers (Price Level, Group Pricing, Item Pricing, override statement)
- section_N2183677.html : Quantity Pricing Schedules (basis options, marginal rates, 4 non-zero levels)
- section_N2183023.html : Assigning a Foreign Currency Price to a Sales Item
- chapter_N2180614.html : Item Pricing chapter (topic list, quantity pricing and Billing Classes)
- article_7133941650.html : Managing Potential Conflicts in Advanced Pricing (tie-breaker, currency behaviour)
- article_5154629643.html : Setting Advanced Pricing Preferences (Price To Use, default Lowest Price)
- section_1215115212.html : How Advanced Pricing Works. The fetch returned 404. Order of checks taken from a search summary of the page. Verify.
- section_1502207768.html : Pricing Sublist / Pricing Matrix (SuiteScript ids, matrix APIs)
- section_4737596252.html : SuitePromotions Overview (types, combinable, Best Offer, 30 auto-apply limit)

## Not verified

- Whether customer Group Pricing outranks the customer Price Level field. Oracle does not say.
- The documented order for Advanced Pricing. Taken from a search summary, because the page could not be fetched.
- Transaction line field ids and the internal id of the Custom price level.
- Whether `line` and `column` on the price matrix count from 0 or 1. Oracle's Pricing Sublist sample uses 1 without stating the base.
- Sublist ids for customer Item Pricing and Group Pricing.
- CSV import column names for price levels and currencies.
- How SuitePromotions discounts relate to price levels. Oracle's overview is silent.
- Minimum quantity by price level (community reports say not available).
- Effective Date Pricing (chapter_1536354469.html): not read. The skill does not describe it.
- Community report of price rules overriding Item Pricing in practice.
