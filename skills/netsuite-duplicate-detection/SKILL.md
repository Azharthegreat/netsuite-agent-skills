---
name: netsuite-duplicate-detection
description: Sets up and uses NetSuite Duplicate Detection and Merge for customers, vendors, partners and contacts: the feature and the Setup > Company > Duplicate Detection preferences, fields to match on, near match, the Manage Record Duplicates page, one-by-one and mass merge, what a merge keeps and loses, and how to find and prevent duplicates with SuiteQL, saved searches, CSV import options and external IDs. Use when a customer list has duplicates, a merge fails or times out, duplicate warnings do not appear, or an integration keeps creating the same record twice.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite Duplicate Detection

Duplicates come from three places: people typing the same customer twice, imports that match on nothing, and integrations that create instead of update. NetSuite has a built-in detect-and-merge feature for four entity types, but it checks only the fields you tell it to, it needs every selected field to match, and a merge cannot be undone. This skill configures detection to catch what the business means by a duplicate, finds the existing ones, merges safely, and closes the source of new ones.

## When to use
- A customer, vendor, partner or contact list has duplicates to clean.
- Duplicate warnings do not appear, or appear on the wrong records.
- A merge fails, times out or leaves login access in a bad state.
- An import or integration creates duplicates.
- Someone asks what a merge moves and what it loses.

## Workflow
1. **Define "duplicate" in field terms.** Same email? Same company name and phone? Same tax number? Write the rule per record type. Remember that Oracle's matching needs every selected field to match, so selecting email and phone finds only records that share both.
2. **Enable the feature.** Setup > Company > Enable Features, Company subtab, Data Management section: Duplicate Detection & Merge. Oracle's pages name the subtab slightly differently (Company or General), so look for it in Data Management. Without it the Merge button does not appear. Changing account settings needs the user's approval, so ask first.
3. **Set the preferences.** Setup > Company > Duplicate Detection (look under Company Management in the Company menu). Three subtabs: Detection, Excluded Domains, Other. On Detection choose which record types to monitor (Customer, Vendor, Partner, Contact) and the Fields to Match On. Optional settings (Oracle): Near Match Detection for typos (accounts using Latin or Cyrillic characters only), Detect Duplicates Across Subsidiaries for customers and vendors, and the record-type toggles. By default NetSuite matches on email address. Custom fields are available if Store Value is checked on the field. Time of Day, Rich Text, Password and Date/Time fields are not offered. Blank fields do not match. Private contacts are excluded.
4. **Wait for the first search.** The initial search can take a while, and alerts and merging are unavailable until it finishes. Do not start merging on a half-finished scan.
5. **Find the existing duplicates.** In the UI: Lists > Mass Update > Entity Duplicate Resolution (Administrator role or Mass Updates permission) searches for all possible duplicates. In a query: use `templates/duplicate-queries.sql`. Review a sample before any merge, because email-based matching can group a shared mailbox (info@, accounts@) that is not a duplicate.
6. **Choose the primary record per group.** Oracle's performance advice: make the entity with the most transactions the primary. The Mass Update merge can pick the primary by Created earliest, Most populated fields or Most recent activity. Decide by business rule, not by default.
7. **Check what blocks a merge** (`references/merge-rules.md`): records can be merged only with the same tax registration number or none on both; full permissions on every entity type involved; conflicting login access; OneWorld subsidiaries; active workflow instances; very large transaction counts.
8. **Rehearse in sandbox.** Merging is data-intensive and complex merges (many transactions, custom fields, workflows) can time out. Test a few groups and a large one in sandbox. For a one-off merge, the Prolong Timeout box on the merge page reduces timeout errors (Oracle).
9. **Get approval and merge in small batches.** Merges cannot be reversed for customers. Show the user the groups, the primaries and the sample. Merge ten, check them, then continue.
10. **Verify.** Check the target's data, the transaction count (it should equal the sum), the System Notes entry with Duplicate Resolution in the Context column, and that the source no longer appears. Note that System Notes are not transferred from the duplicate to the primary.
11. **Close the source.** Prevent new duplicates (see `references/prevention.md`): CSV Prevent Duplicate Records, an external ID key for integrations, and a pre-check in scripts.

## Rules
- Duplicate Detection supports four record types: Customer, Vendor, Partner and Contact. Transactions and items are not covered.
- A merge moves the transaction history to the primary. Original data such as the entity name is kept on the transactions so the history is preserved.
- A merge is field by field. If the primary's field is empty the duplicate's value is added. If the primary has a value, the primary's value is kept and the duplicate's is lost (Oracle).
- The duplicate record is deleted by the merge, and a customer merge cannot be reversed (Oracle). Export both records first.
- System Notes of the duplicate are not carried over. Transactions linked to the duplicate get updated, their last modified dates change, and their System Notes show the Duplicate Resolution process as the updater.
- Records with login access and different emails can be merged only if Resolve Duplicates with Conflicting Login Access is set to By deleting the duplicates' access. The default, Manually, requires removing one record's login access first. That person then uses the primary record's login, so tell them.
- You need full permissions on every entity type involved: two vendors need full Vendor, two individual customers need full Contact and Customer, a customer-vendor entity needs both.
- Oracle's pages give different statements for OneWorld: the setup page says records with different subsidiaries cannot be merged, another page says entities from different subsidiaries can merge only if they are the same type, and a customer page says customers shared across subsidiaries merge only if they have no vendor relationship. Treat as verify in your account, and test with your subsidiaries before promising anything.
- Mass Update merge: Lists > Mass Update > Mass Updates, expand Duplicate Resolution, choose the record type, set Primary Selection Mode and Record Selection Mode, apply criteria. Oracle states the number of records is not limited, and recurring merges can be scheduled. A scheduled merge is a standing rule that deletes records. Ask before creating one.
- Detection does not stop concurrent creation: two users importing similar records at once, or two import threads, can both succeed (Oracle).
- A Merge Time Out Error can occur. Oracle has a page on resolving it. Merge smaller groups, or put the larger entity first.

## Output
1. The duplicate definition per record type and the matching fields chosen.
2. The settings changed, with before and after, and what needs the user's approval.
3. The groups found: count, a sample, risky groups (shared mailboxes, big transaction counts, login access, subsidiaries).
4. The merge plan: primary rule, batch size, order, rollback (an export of both records).
5. The verification result per batch.
6. The prevention steps for the source of the duplicates.
7. A line for anything not verified.

## Example
Request: "We have 2,000 duplicate customers after the import. Merge them."

Answer shape: ask how a duplicate is defined (same email, or company name plus phone) and find the groups with SuiteQL on lowercase email. Report that 140 groups come from info@ mailboxes shared by different companies and are not duplicates, and 60 groups include customers with login access and different emails. Propose the primary rule (most transactions), exclude the shared mailboxes, set the login access preference only with the user's approval, export both records for every group, rehearse in sandbox, merge ten in production, verify the transaction counts, then continue in batches. Add Prevent Duplicate Records to the saved import and an external ID key to the integration.
