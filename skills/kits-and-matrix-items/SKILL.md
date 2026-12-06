---
name: kits-and-matrix-items
description: Chooses between item groups, Kit/Package items and matrix items in NetSuite and sets them up correctly. Covers kit member rules, kit pricing and commitment, matrix parent and child items, matrix options, the Matrix Item Name Template, Update Matrix, CSV import of matrix children, and which fields live on the parent versus the child. Use when a kit will not fulfill or invoice, kit members changed after orders were entered, matrix children are missing or misnamed, a matrix import fails or leaves wrong accounts, or someone asks whether to use a kit, a group or a matrix.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Kits, Item Groups and Matrix Items

Teams reach for a kit when they need a matrix, or for a group when they need a kit, and find out after orders are in. A kit mismatch error blocks fulfillment. A matrix import that leaves child items on the wrong income account posts revenue to the wrong place. This skill picks the right item type first, then checks the setup rules for that type.

## When to use
- Someone asks which of an item group, a Kit/Package or a matrix item fits a sales scenario.
- A kit order will not fulfill, will not invoice, or shows a mismatch error after the kit members changed.
- Matrix children are missing, named wrongly, priced wrongly, or an import created odd records.
- A parent edit did not reach the children, or a child edit did not save.

## Workflow
1. **Pick the type from the need.** Use `references/item-type-comparison.md`. Short form: an item group totals its members' prices and is for entering items together quickly. A Kit/Package is sold as one item with its own price and its members are relieved from stock. A matrix item is one parent with child items for each option combination, such as colour and size. An assembly is built from components, see `assembly-work-orders`. Matrix items cannot be created for groups or kits.
2. **For a kit, confirm the members.** Member types Oracle allows: description, inventory, non-inventory, other charge, service, kit, gift certificate and assembly. Kit stock is not tracked on the kit. The record cannot show an available quantity. Kits and their components cannot be set to Do Not Commit.
3. **For a kit with bin, serial or lot members, check the fulfillment path.** NetSuite reads the current kit definition when the fulfillment is saved. If members were added or removed after the order was entered, a mismatch error appears. Oracle's fix: edit and save the sales order, or use the special mass update to push the new kit quantities into open sales orders. A kit with bin-managed members cannot be invoiced or sold as a standalone invoice or cash sale: enter a sales order, fulfill it, then bill from the order or fulfillment.
4. **For a matrix, confirm the feature and the options.** Matrix Items is enabled at Setup > Company > Enable Features, Items & Inventory subtab. Create the options either with the Matrix Item Assistant, or manually with a custom list per option and a custom item field per list (and a custom transaction item option for a SuiteCommerce store). Combinations are capped at 2000 per matrix.
5. **Create children by selecting options.** Lists > Accounting > Items > New, Create Matrix Items next to the item type, Matrix subtab, select options, Create Matrix, clear Include for unwanted combinations, Submit. Parent settings apply to all children when created, for example Display in Web Site.
6. **Set the naming rule on the parent.** Lists > Accounting > Items > Edit parent > Accounting subtab > Matrix Item Name Template. The template must include every matrix option for the item. Use the Insert Item Attribute and Insert Matrix Option lists so NetSuite writes the tags, and add separators. Apply it to existing children with Actions > Update Matrix and Submit. Oracle does not document the tag syntax, so do not type tags by hand.
7. **Edit at the right level.** Only these fields save on a child: Item Name/Number, Display Name/Code, Vendor Name/Code, Purchase Description, Sales Description, Shipping Cost, Handling Cost, Item Weight, Purchase Price, Sales Price and Reorder Point. Everything else is edited on the parent and pushed with Update Matrix, clearing Include for children that must not change.
8. **Check price, stock and accounts per child.** Each child is tracked and can be priced separately. If child prices differ, the item shows a price range. The parent does not appear on transactions. Whether a child inherits all of the parent's price levels is not stated on the pages used: verify in your account. See `price-levels-and-pricing`.
9. **For an import, build the CSV as one row per record.** See `references/matrix-import.md` and `templates/matrix-import-example.csv`. Import in a sandbox first, then compare a parent and two children field by field before running the full file.
10. **Stop before mass changes.** Update Matrix, Remove Matrix Options, delete and CSV import write many records. Confirm with the user, sandbox first.

## Rules
- Item group pricing depends on member prices. Kit pricing does not. A kit can have several price levels and can be priced below the sum of its members.
- A kit sale posts revenue for the kit item, not for each component, and inventory activity is on the members. Oracle points to its Auto-Expansion of Kit Items topic for revenue recognition: verify in your account.
- A partially fulfilled kit shows quantity 0 on printed invoices (Oracle).
- To show member pages from a kit on the web or transactions, check Display Components on Transactions on the Purchasing/Inventory subtab.
- Matrix item types Oracle lists: inventory, lot numbered inventory, serialized inventory, non-inventory, other charge, assembly and service.
- CSV import: Matrix Type is Parent Matrix Item or Child Matrix Item. Subitem of holds the parent's name on child rows and is blank on the parent. Matrix option columns must be mapped manually and are labelled Matrix Option followed by the custom list name.
- CSV import does not copy parent Asset Account, Cost of Goods Sold account or Income Account to children, and NetSuite does not enforce that they match. Set them on every child row.
- CSV import cannot change option values, the parent (Subitem of) or the matrix type of an existing child, and cannot delete options. Units Type is inherited in the UI but must be mapped for parent and children in an import.
- Facet fields: when using non-matrix options as facets, import identical values on all children or the facet filter may misbehave.
- Delete and removal limits: a matrix item or child that appears on a transaction cannot be deleted, matrix options used on other transactions cannot be removed, and at least one option must remain.
- With Multiple Units of Measure you cannot edit Units Type on the parent while a child has a units type assigned.
- Revision Control cannot be set on a matrix parent, but it can be on subitems.
- Reorder Point is editable per child, so reorder rules for children can differ. See `reorder-points-demand-planning`.

## Output
1. The recommended item type with the reason in one line.
2. The setup steps for that type with menu paths, or the diagnosis of the failure.
3. For matrix work: the option lists, the name template as built with the insert lists, and the parent and child field split.
4. For imports: the CSV header row, the mapping notes and the test plan.
5. Anything not verified.

## Example
Request: "Our hoodie comes in 4 colours and 5 sizes. Do we make 20 items, a kit, or what?"

Answer shape: a matrix item with two options (colour, size), 20 combinations, well below the 2000 cap. Create a custom list and custom item field for each option, or use the Matrix Item Assistant. Build the parent first, set accounts and Display in Web Site on the parent so all children get them, set the Matrix Item Name Template with both options, then create the children and clear any combination you do not sell. A kit does not fit, because a kit sells fixed member items together and does not track option stock. Tell the user that child sales price and reorder point can be changed per child, and everything else comes from the parent via Update Matrix.

See also `references/item-type-comparison.md`, `references/matrix-import.md`, `lot-and-serial-numbers`, `bins-and-wms-basics` and `netsuite-csv-import-mapper`.
