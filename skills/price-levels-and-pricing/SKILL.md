---
name: price-levels-and-pricing
description: Explains how NetSuite decides an item price on a transaction line: Base Price, price levels, quantity pricing and schedules, customer Price Level, pricing groups, customer Item Pricing, Advanced Pricing price rules, multi-currency prices, and SuitePromotions basics. Covers which price wins, why a line shows an unexpected rate, and how scripts and imports set prices. Use when a sales order or invoice picks the wrong price, a customer price is ignored, a foreign currency price is blank, or someone must set prices by script or CSV.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite Price Levels and Pricing

"Why did this line price at 120 when the customer has a 100 deal?" is a pricing-precedence question, and the answer sits in one of five places: the line itself, the customer's Item Pricing, the customer's pricing groups, the customer's default Price Level, or a price rule. Add currency and quantity breaks and the cause is rarely the one the user suspects. This skill gives the order NetSuite checks and a fixed way to trace a single line.

## When to use
- A line shows a rate that does not match the customer's agreed price.
- A price is blank or wrong in a foreign currency.
- Quantity breaks do not apply, or apply to the whole line instead of the extra units.
- A promotion changed a total and nobody knows how.
- A script or CSV import must set item prices or price levels.

## Workflow
1. **Pin down the line.** Get the item, customer, currency, quantity, date and subsidiary. On the transaction line read the Price Level column and the Rate.
2. **Which features are on?** Setup > Company > Enable Features, Transactions subtab: Multiple Prices, Quantity Pricing, Advanced Pricing, Multiple Currencies, Promotion Codes, SuitePromotions. The rules differ per feature set. See `references/precedence.md`.
3. **Trace the price** in this order, stopping at the first level that returns a value:
   a. The line was edited by hand: Price Level = Custom and a typed Rate wins over lookups.
   b. Customer record > Financial > Item Pricing (item plus price level).
   c. Customer record > Financial > Group Pricing (pricing group plus price level).
   d. Customer record > Financial > Price Level.
   e. The item's Base Price.
   Oracle states that b overrides c and d. It does not state how c and d rank, so test that pair.
   With Advanced Pricing on, price rules join this chain. `references/precedence.md` has Oracle's stated order.
4. **Read the price on the item.** Item record > Pricing (or Sales/Pricing) subtab: the cell for that price level, currency subtab and quantity column. A blank cell is the usual cause of a fallback.
5. **Check quantity pricing.** Item's quantity pricing schedule, the Calculate Quantity Discounts basis, and Use Marginal Rates.
6. **Check promotions.** Transaction Promotions subtab, and the promotion's rules.
7. **Propose the fix** and say what writes: item price edits, customer price level edits, mass updates and imports change data for every future order. Test in a sandbox. Do not edit prices in production without a yes. Existing orders keep their saved rates until edited.
8. **Retest** by creating a draft line (not saved) for the same customer, item, quantity and currency.

## Rules
- Multiple Prices must be on (Setup > Company > Enable Features > Transactions) for price levels. Up to 1,000 price levels can be created.
- Create a level at Setup > Accounting > Accounting Lists > New > Price Level. Markup/Discount % is a positive or negative number applied to the Base Price level, rounded to 0.01%. Update Existing Prices updates items using the level.
- Prices for each level still have to exist on item records. An empty cell is not filled for you unless the level is derived and Update Existing Prices was used.
- Oracle states: item price levels set on the customer's Item Pricing subtab override both the customer's Price Level field and the pricing group levels. Oracle does not state how the customer Price Level and group levels rank. Test your account.
- If no custom level applies, the customer gets the basic price.
- On a transaction, a user can still pick another price level or type a Rate, selecting Custom.
- Quantity pricing schedules (Lists > Accounting > Quantity Pricing Schedules > New): at most 4 non-zero quantity levels. Basis options: By Line Quantity, By Overall Item Quantity, By Overall Parent Quantity, By Overall Schedule Quantity. Use Marginal Rates checked: each bracket is discounted on its own. Cleared: the discount applies to all units sold. The number of quantity columns is set by Maximum # of Quantity-based Price Levels in Accounting Preferences, Items/Transactions.
- Multi-currency: with Multiple Prices on, enter a price per price level on each currency's subtab of the item. A customer in a foreign currency gets the price entered for that currency. With none entered, NetSuite converts the base currency price. Every item needs a Base Price in the base currency.
- With Advanced Pricing, NetSuite compares only prices that exist in the transaction currency. If none exist it checks the subsidiary's primary currency, and if none, leaves the price blank. Fill every price level in every currency you sell in.
- Advanced Pricing tie-breaker: Setup > Accounting > Accounting Preferences > Items/Transactions > Sales & Pricing > Price To Use if Multiple Prices Found For an Item: Lowest Price (default) or Highest Price. Customer-specific prices beat other prices before the tie-breaker runs.
- SuitePromotions types: item, fixed price item, order, shipping, free gift. Promotions can stack if configured combinable. Best Offer applies the largest discount combination. Up to 30 active promotions can auto-apply per transaction for a date range per location. Promotion rules and price levels are separate: Oracle's overview does not say how they interact. Verify in your account.
- Scripts: the item pricing sublist is a matrix. Use matrix APIs (`getMatrixSublistValue`, `setCurrentMatrixSublistValue`, `commitLine`). Sublist id is `price`, or `price` plus the currency internal id (for example `price1`) with Multiple Currencies. Field `price` holds the amount, `pricelevel` the level name, `discount` Default Discount %. With none of the three pricing features on, the item uses `rate`. See `references/scripts-and-imports.md`.
- CSV import and mass update: Oracle lists Mass Update of item prices and swapping prices between levels. Import field names for price levels were not verified. Map them in Import Assistant and test five rows in a sandbox.

## Output
1. The line's inputs (item, customer, currency, quantity, date).
2. The step in the precedence chain that produced the price, with the field that proves it.
3. The change needed (item cell, customer record, price rule, currency, quantity schedule), flagged as a write.
4. A retest case.
5. A line for anything depending on features you could not check.

## Example
Request: "Customer ACME has Price Level Wholesale but the invoice used Base Price for item WIDGET-1 in EUR."

Answer shape: Wholesale in EUR is probably empty on WIDGET-1. Open the item, Pricing subtab, EUR currency subtab, row Wholesale. If it is blank, NetSuite has no EUR price at that level, so the line falls back (to a converted base price, or blank under Advanced Pricing). Fix by entering the Wholesale EUR price, or by using Update Existing Prices on the level. Existing invoices keep their rate. Confirm with a draft line, and ask before writing item prices.
