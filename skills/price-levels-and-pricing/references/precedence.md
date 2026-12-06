# Which price wins

## Without Advanced Pricing

Stated by Oracle ("Setting Up Price Levels for Customers", "Using Multiple Pricing"):

1. Customer Item Pricing (Customer > Financial > Item Pricing) overrides the customer Price Level and the pricing group levels.
2. Otherwise the customer's assigned custom price level.
3. If no custom level is set, the basic price.

Not stated by Oracle: whether Group Pricing outranks the customer's Price Level field. A community answer puts group pricing above the default level. Test it. A typical test: one item in a group, a customer with a Price Level and a Group Pricing row that differ, a draft sales order line.

Hand edits on the line (Custom level plus a typed Rate) are not part of the lookup. They replace it.

## With Advanced Pricing

From a search summary of Oracle's "How Advanced Pricing Works" (the page itself returned an error when fetched, so verify against the page in your release):

1. Price rules that target a specific customer or customer group.
2. The customer record, in this order: Item Pricing, then Group Pricing, then the customer's Price Level.
3. Price rules that apply to all customers.
4. The item's base price level.

Conflicts, from Oracle's "Managing Potential Conflicts in Advanced Pricing":

1. A customer-specific price beats other prices.
2. If several customer-specific prices qualify, price rule configuration decides.
3. If more than one price still qualifies, Price To Use if Multiple Prices Found For an Item decides: Highest Price or Lowest Price. Default Lowest Price (Setting Advanced Pricing Preferences).

One Oracle Community post reports a price rule overriding Item Pricing and Group Pricing in practice. Unconfirmed. If your line contradicts the documented order, build the smallest test and open a support case.

## Currency

- Only prices in the transaction currency are compared.
- If none exist, NetSuite checks the subsidiary's primary currency, then leaves the price blank.
- Without Advanced Pricing, a customer in a foreign currency with no price in it gets the base price converted into that currency.
- Foreign currency prices are fixed: your company carries the exchange risk.

## Quantity

- Needs Quantity Pricing on and a schedule or manual quantity columns.
- Basis (Calculate Quantity Discounts): By Line Quantity, By Overall Item Quantity, By Overall Parent Quantity, By Overall Schedule Quantity.
- Maximum 4 non-zero quantity levels in a schedule.
- Use Marginal Rates: each bracket discounted separately. Example from Oracle: no discount on the first 100, 5% on the rest. At 150 units, marginal rates apply 5% to 50 units. Without it, 5% applies to all 150.
- Quantity pricing is not compatible with Billing Classes (Oracle's Item Pricing chapter).
- Community reports say minimum order quantity belongs to the item, not to a price level.

## Pricing groups

A pricing group is a set of items. Items get a Pricing Group on the item record (field `pricinggroup`). A customer's Group Pricing subtab maps a group to a price level.

## Promotions

SuitePromotions applies discounts or gifts on the transaction based on promotion rules, separate from the price lookup. Combinable promotions stack. Exclusive ones do not. Best Offer chooses the largest discount. The Promotions subtab on the transaction shows what was applied and, per Oracle, what was not and why (the audit feature). Promotion Codes (coupon codes) are case sensitive.

## Tracing checklist for one line

| Check | Where |
|---|---|
| Line edited by hand | Price Level column = Custom |
| Item Pricing row | Customer > Financial > Item Pricing |
| Group Pricing row | Customer > Financial > Group Pricing, item's Pricing Group |
| Customer Price Level | Customer > Financial |
| Price rules | Advanced Pricing price rules, date range, customer group |
| Item cell | Item > Pricing, currency subtab, level, quantity column |
| Quantity schedule | Item > Sales/Pricing, Quantity Pricing Schedule |
| Promotions | Transaction > Promotions subtab |
| Tie-breaker | Accounting Preferences > Items/Transactions > Sales & Pricing |
