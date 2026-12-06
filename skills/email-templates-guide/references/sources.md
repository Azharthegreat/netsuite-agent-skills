# Sources

Oracle NetSuite Help Center (docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- Working with Email Templates (menu paths, Email Message Template on transaction forms, supported
  transaction types, permissions, attachments, inactivate and delete): `section_N514744.html`
- Creating New Email Templates (Name, Record Type, Subject, Restrict Access, Marketing,
  Categories subtabs, Copy to Account): `section_N515055.html`
- Creating Email Template Categories (CRM Template Categories feature): `section_4534668235.html`
- Customizing Templates for System-Automated Email (System Email Templates, Set Up Company):
  `section_N515295.html`
- Email Templates as XML Definitions (`emailtemplate`, `custemailtmpl`, `usesmedia`, `mediaitem`):
  `section_1515596181.html`
- FreeMarker Syntax (interpolation, sublists, `?has_content`, `FM:BEGIN`): `bridgehead_3785741842.html`
- FreeMarker Data Model (records per email context, node types): `bridgehead_3784766932.html`
- Synthetic Fields for Scriptable Templates (index): `section_3784028533.html`
- Sample Scriptable Templates (`salesorder.item` loop): `section_3784030063.html`
- HTML and FreeMarker for Scriptable Templates (overview): `section_1556902584.html`
- Inserting Subtemplates into Templates (`include`, file id, five second timeout):
  `bridgehead_3867023782.html`
- Sending Transaction Email in Bulk (criteria, recipients, 4 MB template): `bridgehead_3892745797.html`
- render.mergeEmail(options): `section_454332824706.html`
- render.EmailMergeResult: `section_4417244174.html`
- email.send(options) (limits, relatedRecords): `section_4358681681.html`
- Send Email Action (fields, Use Template needs Mail Merge, 10 MB attachments): `section_N2746447.html`
- Testing a Send Email Action (Cc yourself, execution log): `section_4472473260.html`
- Including URLs in Email Templates (account-specific domain tag): `section_4713557156.html`

Not verified and phrased accordingly in the skill:
- Variable names for transaction emails (`transaction`, `entity`); Oracle's data model page read for
  this skill lists records per context but not these names.
- Exact meaning of each `render.mergeEmail` option; Oracle gives one line each.
- Error message text for FreeMarker failures; the error table is derived from the syntax rules.
- Whether an Email Template list parameter type exists for script parameters in every account.
- No built-in "Preview" button is claimed; test with a merge.
