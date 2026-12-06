---
name: external-id-strategy
description: Designs a NetSuite external ID scheme for integrations, migrations and CSV imports: which records support external IDs, uniqueness across record groups, case rules, setting them through CSV import, REST and SOAP, upsert by external ID, and pitfalls such as pipe characters, shared ID spaces and two systems writing the same field. Use when an integration creates duplicates, an import says it could not find a record with an external ID, a REST PUT with eid: fails, or a data migration needs stable keys.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# External ID Strategy

An integration that does not store the NetSuite internal ID has to find the record again some other way, and "search by name, then create if missing" is how duplicate customers are made. External IDs give each record a key your system owns. They also have rules that bite: the key must be unique across a whole record group (a customer cannot share one with a vendor), the match is case-insensitive, two tools writing the same field overwrite each other, and an ID that contains a pipe breaks a REST URL. This skill sets the scheme before the first load.

## When to use
- Designing an integration or migration that must create-or-update records without duplicates.
- A CSV import with External ID mapping fails with "Could not find record with External ID" or creates duplicates.
- A REST `PUT .../eid:...` or SOAP `upsert` fails.
- An ID collision appears between two record types (customer and vendor, for example).
- Deciding what to use as the key when two source systems feed one record type.

## Workflow
1. **Check the record type supports external IDs.** Most do. Oracle's SOAP documentation lists the unsupported ones: Accounting Period, Budget Category, CRM Custom Field, Custom List, Custom Record Custom Field, Custom Record Type, Entity Custom Field, Gift Certificate, Item Custom Field, Item Number Custom Field, Item Option Custom Field, Landed Cost, Other Custom Field, State, Transaction Body Custom Field and Transaction Column Custom Field. Confirm a specific record in the SOAP Schema Browser. Custom record instances can use External ID as a key, but the REST and CSV pages also say some record types, such as custom lists and custom records, do not support External ID as a CSV reference type. Treat custom records as "verify in your account".
2. **Find the record group.** External IDs must be unique across the whole record group, not only within the type. All entity types (Customer, Vendor, Contact, Employee, Partner, Lead, Prospect, Job and others) share one group. All transactions share another, all item types another. Read `references/record-groups.md`.
3. **Design the format.** Prefix with the source and the type, then the source system's own primary key: `shop-cust-10234`, `erp-vend-0042`, `shop-so-558812`. Use only letters, numbers, underscore and hyphen (Oracle's REST rule). No pipe, no spaces, no leading or trailing characters that a spreadsheet could strip, and no meaning that can change (do not use an email address or a name as the key).
4. **Assume case does not matter.** External IDs are case-insensitive in web services references. `ABC-1` and `abc-1` are the same key. Generate IDs in one case and never rely on case to tell two apart.
5. **Pick one writer per record type.** Oracle: use one method (CSV import, SOAP, or scripts) to maintain external IDs for a record type, and only one integrated application should set and update them, so updates do not conflict.
6. **Choose the operation.**
   - REST: `PUT /services/rest/record/v1/<type>/eid:<id>` creates the record if no match exists and updates it otherwise. Needs the external ID in the URL and the PUT method. You can also send `externalId` in a POST body.
   - REST batch: up to 100 records per request, `PUT` uses external ID only for upsert, and if an item has both an internal and an external ID the internal ID wins.
   - SOAP: `upsert` and `upsertList`. Both require an external ID and reject internal IDs. A record type without external ID support fails.
   - CSV import: use Add or Update, and map the External ID field. See `references/channels.md` for reference types and the common error.
7. **Plan cross-references.** To point a record at another by external ID in the same load (a customer with a sales rep, an order with a customer), the target must already exist or load first. Load parents before children. In CSV, set the field's reference type to External ID.
8. **Backfill existing records.** To adopt external IDs on records that already exist, export internal IDs plus your key, then update by internal ID setting External ID. Do this in sandbox first, in one tool, in small batches. Ask the user before writing in production.
9. **Test the failure paths** in sandbox: same ID in different case, same ID on another type in the same group, an ID with a pipe, a missing parent, a retry of the same request.
10. **Record the scheme** in the project docs: format, owner system, which tool writes them, how collisions are handled.

## Rules
- A record is identified by record type plus either external ID or internal ID. Internal IDs are never reused after a delete (Oracle). Oracle's pages read do not say whether an external ID can be reused after the record is deleted. Test in sandbox before a design depends on it, and see `references/pitfalls.md`.
- External IDs are not shown on records by default. Search for them, or add a custom field to display them.
- Do not build logic on the order of internal IDs. Use Date Created or Date Modified.
- In a SOAP update, give either `internalId` or `externalId` in the record reference, not both. If both are given, `internalId` is used.
- A pipe `|` in an external ID is read as a multi-select delimiter in REST. Avoid it. If you inherit one, look it up with a query: `?q=externalId IS "RED|PO|1337"` (Oracle's example).
- REST: external ID values start with `eid:` and are allowed anywhere an internal ID is allowed in the URL. Subresources work too, `.../customer/eid:CID001/...`.
- CSV: reference type External ID is preferred for Add and Add or Update, and for parent-child and ongoing integrations. Internal ID is preferred for Update of data exported from NetSuite. Name is error-prone.
- Oracle's SOAP page says SuiteScript does not support external IDs, while its REST page lists user event scripts among ways the value can be changed. These pages disagree. Test setting and reading the `externalid` field in a script on your record type before you rely on it. Verify in your account.
- Never put real keys in a public repo or ticket. Use placeholders in examples.

## Output
1. The ID format with three examples per record type and the owner system.
2. Which record types in scope support external IDs and their record groups.
3. The operation per channel (REST upsert, CSV Add or Update, SOAP upsert) with the exact request shape from `templates/`.
4. A load order for parents and children.
5. A test list for the failure paths and the result of each test run.
6. A line for anything not verified.

## Example
Request: "Our web shop syncs customers into NetSuite. Every night run creates a few duplicates."

Answer shape: the sync searches by email, and shoppers who change their email create a second customer. Replace the key with the shop's customer id: `shop-cust-<id>` as the external ID, upsert with `PUT .../customer/eid:shop-cust-10234`, and stop searching by email. Check first that vendors imported from the same shop do not also use `shop-cust-` IDs, because customers and vendors share one external ID space. Backfill the existing customers by internal ID in sandbox, then run the nightly job against sandbox for a week before production.
