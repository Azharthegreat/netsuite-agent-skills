# Record groups that share one ID space

From Oracle's "Shared Internal and External IDs". Internal and external IDs are shared among all record types in the same group, and external IDs must be unique across the whole group. A customer's external ID cannot be reused for another customer or any other entity (contact, employee, group, partner, vendor).

| Group | Record types (short form) |
|---|---|
| Account | Account, Tax Account |
| Allocation Schedule | Allocation Schedule, Intercompany Allocation Schedule |
| Entity | Contact, Customer, Employee, Entity, Entity Group, Job, Lead, Other Name, Partner, Project Template, Prospect, Vendor |
| Entity Status | Customer Status, Job Status |
| Event | Activity, Campaign, Case, Event, Issue, Manufacturing Operation Task, Phone Call, Project Task, Resource Allocation, Sales Campaign, Solution, Task |
| Inbound Shipment | Bulk Ownership Transfer, Inbound Shipment, Receive Inbound Shipment |
| Inventory Item | All item types (inventory, non-inventory, service, assembly, kit, group, discount, markup, other charge, payment, description, download, gift certificate item, subtotal, subscription plan, tax group and variants) |
| Payroll Batch | Payroll Batch, Payroll Batch - Add Employees |
| Project Revenue Rule | Fixed Amount, Labor Based and Percent Complete Project Revenue Rules |
| Revenue Recognition Schedule | Amortization Schedule and Template, Revenue Recognition Schedule and Template |
| Timeline | Manufacturing Planned Time, Time, Time Entry |
| Transactions | Every transaction type: sales order, invoice, cash sale, credit memo, estimate, opportunity, purchase order, vendor bill, vendor credit, vendor payment, customer payment, journal entry, item fulfillment, item receipt, work order, return authorization, transfer order, inventory adjustment, and the others on Oracle's page |

## What this means in practice
- `shop-1001` used for a customer blocks `shop-1001` on a vendor, a contact and an employee.
- `shop-1001` used for an invoice blocks it for a sales order and a credit memo.
- Prefix by type inside the format (`cust`, `vend`, `so`, `inv`) so one source key never collides with another type.
- Lists on Oracle's page can change between releases. Reread it before a large load.
