# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- article_163360479619.html : Enabling Lot Numbered Inventory (Lot Tracking)
- section_N2230646.html : Enabling Serial Numbered Inventory (Serialized Inventory, new items only)
- section_N2273046.html : Enabling Bin Management Features (advanced feature, upgrade caveats)
- section_N2271791.html : Advanced Bin / Numbered Inventory Management (Inventory Detail, precision)
- section_0326021504.html : Entering Inventory Details on Transactions or Records (popup, Express Entry, Autogenerate Numbers)
- section_4687606595.html : Inventory Detail Sublist Subrecord Example (purchase order, standard and dynamic, receipt versus issue field)
- section_4696194947.html : Inventory Detail Subrecord on a Body Field Example (assembly build)
- section_4675630276.html : Updating a Sublist Subrecord in SuiteScript 2.1
- section_4706871787.html : Body Field Subrecords and Sublist Subrecords
- section_N3744760.html : Inventory Detail (SOAP, restrictions, parent context rule, assignment fields)
- section_N3720360.html : Lot Numbered Inventory Item (SOAP, 2011.2 endpoint)
- section_N3728128.html : Serialized Inventory Item (SOAP, feature path)
- article_163360798322.html : Viewing Lot Numbered Inventory Item Records (expiry warning preference, lot record fields)
- article_71145905686.html : Common Scenarios Affecting Numbered Inventory (lot versus location availability)
- subsect_96151731732.html : Avoiding Quantity Mismatches when Committing Numbered Inventory
- section_1515696627.html : Inventory Status
- section_N2312176.html : Fulfilling Transfer Orders (serial and lot entry)
- section_161981128590.html : Creating an Inventory Worksheet (lot and serial items excluded)
- section_0817015947.html : Inventory Number (REST record id inventorynumber, Issue Inventory Number selects existing numbers)

Other public references:

- SuiteScript Records Browser, Inventory Detail (https://www.netsuite.com/help/helpcenter/en_US/srbrowser/Browser2020_1/script/record/inventorydetail.html): `issueinventorynumber` on the `inventoryassignment` sublist is a select field, so it takes the internal id of an inventory number record.
- Oracle NetSuite community thread "Invalid issueinventorynumber reference key" (https://community.oracle.com/netsuite/english/discussion/4500399): the error returned when the field gets a value that is not a valid inventory number id.

## Not verified

- Uniqueness scope of `receiptinventorynumber`. Oracle's example says "use a unique value" without a scope. The per item rule and the lot top-up behaviour come from widely known NetSuite behaviour.
- Script ids for bin number, to bin number, expiration date and inventory status on the assignment sublist. The SOAP page lists the first three in camel case. The status field is not on it.
- The exact label and position of the expiration date column in the Inventory Detail popup.
- Costing method behaviour for lot numbered and serialized items.
- The error raised when assignment quantities do not equal the line quantity.
- The error message texts in `references/common-errors.md`. They come from community threads, not Oracle documentation.
- Client script use of the subrecord. Oracle's SOAP page and a search summary mention client SuiteScript. Test before using.
- Lot Auto Numbering SuiteApp behaviour and install steps. It is a SuiteApp. Not covered here.
