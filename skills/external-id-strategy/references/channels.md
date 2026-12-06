# External IDs by channel

## CSV import
- Import Assistant: Setup > Import/Export > Import CSV Records.
- Data Handling: Update when every row exists already, Add or Update when rows are a mix (Oracle).
- Reference type for a mapped list or record field (Field Mapping, edit icon next to the field):
  - External ID: your own string. Preferred for Add and Add or Update, parent-child, auto-generated numbers, ongoing integrations and migration.
  - Internal ID: a number. Preferred for Update of data you exported from NetSuite.
  - Name: error-prone. Spacing differences from HTML rendering can break matches.
  - Script ID: custom list values or custom record instances.
- Use one method to maintain external IDs, CSV or SOAP, not both (Oracle).
- Custom lists and some custom records do not support External IDs as reference types (Oracle).
- Common error: "Could not find record with External ID". Reported by a community answer, not Oracle documentation: it appears when Update is selected and the ID does not exist yet. Use Add or Update.
- Duplicates inside one CSV file are not caught by Duplicate Detection. Deduplicate the file first (see the `netsuite-duplicate-detection` skill).

## REST record service
- URL form: `.../services/rest/record/v1/<recordType>/eid:<externalId>`.
- Allowed characters: letters, numbers, underscore, hyphen. A pipe is read as a multi-select delimiter.
- Create with the key in the body:
```
POST /services/rest/record/v1/customer
{ "externalId": "shop-cust-10234", "companyName": "Example Co", "subsidiary": { "id": "1" } }
```
- Upsert: `PUT /services/rest/record/v1/customer/eid:shop-cust-10234` with the body. Creates if no record has that external ID, updates if one does. PUT with external ID in the URL is the only way to upsert.
- Batch (async): up to 100 records per request, `Prefer: respond-async`, sequential by default (use sequential for parent-child), `Prefer: batch-processing="parallel"` for independent work. PUT upserts by external ID only. If an item has both IDs the internal ID takes precedence. A submission returns HTTP 202 and a job location. Limits depend on your account, governance and licence, so confirm them.
- GET and DELETE collections accept `ids` values as internal IDs or `eid:` values.

## SOAP web services
- `externalId` is an attribute of RecordRef. Set it on add or update.
- `upsert` and `upsertList` create or update by external ID. They require it, reject internal IDs, and fail on record types that do not support it (error text reported as INVALID_RCRD_TYPE by a search summary, verify the wording).
- Case-insensitive. One RecordRef can use `internalId` or `externalId`. If both are sent, `internalId` is used.

## SuiteScript
- Oracle's SOAP documentation says SuiteScript does not support external IDs. Oracle's REST documentation says external IDs can be changed through CSV import, user event scripts or web services. Test in sandbox that your record type exposes the `externalid` field to scripts, and confirm the field id for searches, before relying on it.

## Finding records by external ID in the UI
- External IDs are not on the record form. Add a saved search column or a custom field to show them. Check the search's field list for External ID (verify the label in your account).
