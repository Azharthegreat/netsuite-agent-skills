---
name: custom-record-designer
description: Designs a NetSuite custom record type before anyone creates it. Covers record name and script ID, Name field versus autonumbering, fields, parent and child records ("Record is Parent"), Access Type and role permissions, inline editing, Allow Quick Search, and the SDF customrecordtype XML, and decides when a custom list is enough. Use when someone says "we need a custom record for...", "custom record or custom list", "child records on a parent", "custom record permissions", "customrecord_ script id", "allow quick search", or needs customrecordtype XML.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Custom Record Designer

A custom record built in a hurry carries three decisions that are expensive to undo. The script ID is referenced by scripts and searches, and changing it breaks them with no warning. Autonumbering cannot be removed once numbers are assigned. The access model decides whether every employee can create, edit and delete the data. This skill settles those first, then lists the fields, the relationships and the SDF object, so the record is built once.

## When to use
- A new business object needs its own table: a log, a register, a request, a configuration table.
- Someone asks "custom record or custom list", or how child records show on a parent.
- A custom record exists and its permissions, numbering or search behaviour is wrong.
- A `customrecordtype` XML file has to be written or reviewed.

Not for: a single extra field on a standard record (use `custom-field-designer`), or a classification that must post to the GL (use `custom-segments-guide`).

## Workflow
1. **Collect the facts.** What is one row (one equipment item, one service visit)? Who creates, edits, deletes and only views it? Expected row count? Which records point to it or does it point to? Do scripts, CSV imports or integrations write to it? Stop and ask if the user cannot say who may edit it.
2. **List or record?** A custom list is for small, fixed sets of names. Oracle says keep each list to 1,000 values or fewer, and CSV import is not available for lists over 25,000 values. If each entry needs a second attribute, its own permissions, a form, scripts or child rows, it is a custom record. If the values classify transactions on the GL, see `custom-segments-guide`.
3. **Name and ID.** Name is required, 40 characters. The ID gets the `customrecord` prefix. Start your part with an underscore and a short group prefix (Oracle suggests prefixes such as `_mktg`, `_serv`). Keep the full script ID within 28 characters (Oracle's naming table gives 28 for record types and does not say whether the prefix counts, and the SDF reference says 40: verify in your account). Field IDs use `custrecord`, limit 30. Decide now: Change ID exists, but scripts using the old ID break.
4. **Name field or numbering.** Include Name Field checked: a required Name is the first field. Unchecked: entries are numbered automatically. Autonumbering settings are Prefix, Suffix, Minimum Digits (0 to 20), Initial Number, Allow Override. Once numbers exist they cannot be removed, and the generated number is not the internal ID. Concurrent scripts creating records can produce duplicate IDs, so create them one at a time.
5. **Fields.** For each field give label, type, mandatory, List/Record target, Store Value, and who may see it. Hand the detail to `custom-field-designer`. The Fields subtab appears only after the first save. Custom segments applied to the record show there with `cseg` IDs.
6. **Relationships.** For a child record, add a List/Record field on the child that points to the parent and check Record is Parent. The parent must be saved before children are added. Then set the child settings from `references/settings-map.md`: Records are Ordered, Show Remove Link, Allow Child Record Editing, Allow Delete.
7. **Access model.** Pick one Access Type: Require Custom Record Entries Permission (default; grant on each role under Permissions > Lists > Custom Record Entries), Use Permission List (set on the record's Permissions subtab; roles get it under Permissions > Custom Records), or No Permission Required for Internal Roles (every employee gets create, read, update and delete). Default to the first or second. Use the third only for non-sensitive data and add SuiteScript or SuiteFlow checks.
8. **UI and search flags.** Decide Allow UI Access, Allow Quick Search, Allow Quick Add, Include in Global Search, Include in Search Menu, Enable System Notes, Enable Optimistic Locking, Enable Inline Editing, Show Notes, Allow Attachments.
9. **SDF.** Fill `templates/customrecord_example.xml`. The file is named `<scriptid>.xml` in the project Objects folder. Add the manifest features named in Rules. Deploy to a sandbox first and ask the user before any production deploy.
10. **Hand back the design sheet** (see Output) and a list of items marked "verify in your account".

## Rules
- Permissions restrict entries. The record type owner always has full access in any role.
- No Permission Required for Internal Roles keeps external and unauthenticated users at None by default. External Roles Access and Unauthenticated Users Access levels are None, View, Create, Edit, Full. Oracle warns to use abundant caution before raising them.
- Allow UI Access cleared blocks the UI and disables Allow Mobile Access, Allow Quick Search, Allow Quick Add and Include in Search Menu. Use it for script-only tables.
- Include in Search Menu cleared hides the type from search record lists. It is not security. Use permissions.
- Allow Quick Search needs Allow UI Access. Enable Inline Editing shows only if the Inline Editing feature is on (Setup > Company > Enable Features, Company subtab, Data Management).
- Show Remove Link must be checked before Allow Child Record Editing is available, and that must be checked before Allow Delete. Deleting a child from the parent needs Full permission on the child type, and removing only the link needs Edit.
- Allow Child Record Editing makes a parent save process every child. With many children, saves slow down or time out. Children cannot be edited or deleted in a parent with more than 10,000 child lines.
- A child may not appear on forms of a parent created by transforming another record (for example a custom child of Sales Order on orders transformed from quotes).
- Maximum instances per record type: 2,000,000,000.
- With autonumbering on, the Name search criterion matches Name values only. Search by generated number with the ID criterion.
- An inactive record type cannot be picked in entity, item or transaction lists.
- In SDF the Managers, Translation and Online Forms subtabs are not supported.
- SDF flags that need manifest features: `enabledle` needs EXTREMELIST, `enablemailmerge` needs MAILMERGE, `enablenametranslation` needs MULTILANGUAGE, `customsegment` needs CUSTOMSEGMENTS.
- Community reports say saving a field marked Record is Parent can fail with "must have full access for all users". Oracle's pages used here do not document it: verify in your account.
- Never put a real account, role or script ID in a shared file. Use `customrecord_example` style placeholders.

## Output
1. **Design sheet:** record name, script ID, Name field or numbering settings, owner.
2. **Field table:** label, `custrecord_` ID, type, mandatory, target, notes.
3. **Relationships:** parent, child, and the four child settings with reasons.
4. **Access model:** Access Type, roles and levels, external or unauthenticated access (normally None).
5. **UI flags:** the values chosen for each flag in step 8.
6. **SDF files** from the template, plus manifest features needed.
7. **Test plan:** create, edit, delete as each role, search, child sublist, one script write.
8. **Not verified:** anything the user must confirm in their account.

## Example
Request: "Techs log a service visit against each piece of equipment. Managers can edit visits, techs can only add and view."

Answer shape: two record types, `customrecord_example_equipment` (parent, Name field on) and `customrecord_example_visit` (child). The visit gets a List/Record field to equipment with Record is Parent, Show Remove Link on, Allow Child Record Editing off to keep equipment saves fast, Allow Delete off. Access Type is Use Permission List: techs Create, managers Edit, with Edit restricted to records they or subordinates created if wanted. Allow Quick Search on for equipment, off for visits. Autonumber visits with prefix `V-` and 5 digits, Include Name Field off. SDF files for both, sandbox deploy first. Flag the 28 versus 40 character ID limit and the Record is Parent permission message as "verify in your account".
