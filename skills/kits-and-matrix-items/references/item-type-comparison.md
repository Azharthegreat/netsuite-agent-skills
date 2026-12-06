# Item group, Kit/Package, assembly and matrix item compared

From Oracle's Groups, Assemblies, and Kit/Packages, Kit/Package Items and Matrix Items topics. Oracle's comparison table is partly garbled in places, so rows marked "verify" come from the surrounding text.

| Question | Item group | Kit/Package | Assembly | Matrix item |
|---|---|---|---|---|
| What is it | Members entered as one unit on a transaction | Members sold as one item | Built from components, tracked as one item | One parent, child item per option combination |
| Price | Depends on member prices (totalled) | Independent of members, several price levels allowed | Independent | Per child, parent price is not used on transactions (verify) |
| Stock | Tracked on each member | Tracked on members only. Kit shows no available quantity | Tracked on the assembly and on components | Each child tracked separately |
| Stock effect on sale | Each member reduced by quantity sold | Members reduced | Assembly reduced (built beforehand) | Child reduced |
| Revenue | Not described | Posts to the kit item, not each component | Assembly item | Child item |
| GL accounts | No separate accounts | A separate income account can be set | Own cost of goods sold, income and asset accounts | Parent accounts apply to children on creation, set per child on import |
| Member types | Inventory, non-inventory, assembly, kit, service | Description, inventory, non-inventory, other charge, service, kit, gift certificate, assembly | Inventory, non-inventory, assembly, service, other charge | Not applicable |
| Do Not Commit | Not stated | Not allowed for kit or components | Allowed | Allowed (verify) |
| Can be a matrix | No | No | Yes | Yes |
| Appears on transactions | Yes | Yes | Yes | Children only |

## Picking quickly

- Same products always together, price is the sum: item group.
- Bundle with its own price and members relieved from stock: Kit/Package.
- You make it and need a build record and cost roll: assembly, see `assembly-work-orders`.
- Same product in sizes or colours: matrix item.
- Bundle of sizes and colours: a kit whose members are child items, not a matrix of kits. Matrix items cannot be created for kits.

## Kit fulfillment facts

- NetSuite takes the current kit definition at fulfillment for kits with bin, serial or lot members.
- Mismatch error after a member change: edit and save the sales order, or run the special mass update to force the new kit member quantities into the open sales order.
- Bin members block standalone invoices and cash sales for the kit.
- Related Oracle topics: Updating Kits with Bins, Entering Serial and Lot Components on the Item Record for the Kit, Auto-Expansion of Kit Items.
