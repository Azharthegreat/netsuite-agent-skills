# Preventing duplicates

## Manual and list entry
Duplicate Detection warns on creation and on quick add or edit. It warns, it does not block. Train users to open the linked possible duplicate before saving.

## CSV import
Option: Prevent Duplicate Records, in Advanced Options on page 2 of the Import Assistant.
- Appears only if Duplicate Detection & Merge is enabled and at least one Detect (Record Type) Duplicates option is set on the Duplicate Detection page.
- Types: Contact, Customer, Partner, Vendor.
- Checked: a flagged row fails with "Duplicate record was detected." Other rows still import.
- Unchecked (the default): the duplicate is created and marked, and appears in Entity Duplicate Resolution for review.
- It can be set per saved import.
- Gaps (Oracle): two users importing similar records at once, or multi-threaded processing of two similar rows, can both succeed.
- Duplicates inside the file itself are not caught (third-party guide). Deduplicate the file first with a spreadsheet or a query.

## Integrations and scripts
- Oracle's pages read do not say that Duplicate Detection runs for SOAP, REST or SuiteScript record creation. Verify in your account with a test record in sandbox. Do not rely on it.
- Use an external ID as the key and upsert instead of create (see `external-id-strategy`). This is the strongest prevention for integrations.
- If an external ID is not possible, search first for a stable key (tax number, a customer number from the source) and create only if nothing returns. Do the check and the create close together, and expect a race if two runs overlap, so serialise the job.
- Match on a normalised value: lowercased and trimmed email. Check the function support in SuiteQL (LOWER and NVL are supported, TRIM was not confirmed in Oracle's list, LTRIM and RTRIM are).
- Do not use name as the key. Names change and collide.

## A User Event script as a guard
A `beforeSubmit` on create can search for an existing record with the same key and throw an error. Cost: a search per create. Keep the check cheap (a filter on one indexed key) and make it skip imports you already protect. This blocks users and integrations alike, so ask before deploying it to production.

## Review loop
Run `templates/duplicate-queries.sql` monthly and report the group count. A rising count means a source is not covered.
