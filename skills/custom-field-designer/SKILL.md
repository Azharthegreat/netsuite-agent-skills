---
name: custom-field-designer
description: Designs NetSuite custom fields on entity, item, transaction body, transaction column, CRM and other records. Chooses the category and type, Store Value, sourcing and filtering, defaults, Applies To, display type, access levels and search or SuiteQL availability, and writes the SDF object. Use when someone asks "which custom field type", "custbody or custcol", "custom field not showing on the form", "what does Store Value do", "sourcing not working", "formula field missing from search", "hidden custom field", or needs entitycustomfield or transactionbodycustomfield XML.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Custom Field Designer

Most custom field trouble comes from decisions made on the first screen. The wrong category means the field never shows where it was needed. The wrong type deletes stored data when it is changed later. An unticked Store Value leaves a field out of search results. A sourced field is quietly overwritten or left blank because its Display Type is Hidden. This skill walks those choices in order and writes the SDF object last.

## When to use
- A new field is requested on any standard record, or a custom record gets its first fields.
- A field does not appear on a form, a search, a SuiteQL result or a transaction line.
- A sourced, defaulted or formula field gives the wrong or empty value.
- An `entitycustomfield`, `itemcustomfield`, `crmcustomfield`, `transactionbodycustomfield`, `transactioncolumncustomfield` or `othercustomfield` XML file is needed.

Not for: a whole custom record type (`custom-record-designer`), or a dimension that must post to the GL (`custom-segments-guide`).

## Workflow
1. **Capture the need.** What data, entered by whom, on which record and where on it, who reads it, which searches, reports, scripts or integrations use it, and where the value comes from (typed, defaulted, sourced from another record, calculated).
2. **Pick the category** from `references/field-types-and-sdf.md`. Entity fields go on relationship and employee records, item fields on item records, CRM fields on activity, marketing and support records, body fields once per transaction, column fields once per line, item number fields on lot and serial records, other record fields on everything else including custom records. The category decides the ID prefix: `custentity`, `custitem`, `custevent`, `custbody`, `custcol`, `custitemnumber`, `custrecord`. Limit 30 characters.
3. **Pick the type.** Check the limits table in the reference. Changing type later can delete stored data, so decide now. Common traps: Free-Form Text is 300 characters, Text Area 4,000, Long Text 1,000,000 in the UI but 100,000 through SuiteScript. Date/Time is a separate type from Date. Help and Inline HTML are not stored data.
4. **Decide Store Value.** Checked (default): the value is saved when the record is created and is not updated when related values change. Cleared: reevaluated on page load and save, and the field is not available in search results (Oracle states this for formula fields). A cleared field cannot also be used in duplicate detection criteria.
5. **Sourcing and filtering.** Source List is the field that points at the other record, Source From is the field to copy, and its type must match the custom field's type. For List/Record fields, Source Filter by narrows the values. Filtering choices on a List/Record field uses `customfieldfilters`, which do not work when the target is a custom list.
6. **Defaults and validation.** Mandatory, Default Checked, Default Value (NetSuite tags allowed on text types), Dynamic Default (Current Date/Time, Current User and so on), Default Selection, Minimum and Maximum Value, Maximum Length. A required field cannot be Disabled unless it has a default.
7. **Applies To and display.** Tick the record types, then set Subtab, Display Type (Normal, Disabled, Inline Text, Hidden), Help. Hidden is display only, not security. For item fields set the item types and Subtype (Both, Purchase, Sale for non-inventory, service and other charge items).
8. **Access.** Set the default access level and search or reporting level, then per role, department or subsidiary if needed. Setting any level to None blocks Global Search indexing for the field.
9. **Check search and SuiteQL.** Custom fields are queried by script ID. In SuiteQL IDs are not case sensitive, and `oa_columns` lists them. Oracle notes that a SuiteQL query on a custom transaction body field does not return data from its UI subtabs. Multiple Select values live in a mapping table named `map_<source_recordtype>_<fieldid>`. If unsure about a field type or a stored-versus-unstored field in SuiteQL: verify in your account.
10. **Write the SDF object** from `templates/` and the reference. Sandbox first. Ask before any production deploy. Hand back the field sheet from Output.

## Rules
- The field ID is the prefix plus your part. Start your part with an underscore. Change ID exists but breaks scripts that use the old ID, with no warning.
- Matrix Items on a custom item field forces the type to Multiple Select and the subtab to Matrix.
- List/Record and Multiple Select ignore standard security on the option list: users can select records they cannot view, though they cannot edit them without permission.
- Multiple Select fields cannot be sourced. Sourcing does not work when Display Type is Hidden. Sourced fields are not available for inline editing or mass updates.
- Changing the type, or the target list or record, of a field removes sourcing and filtering that depended on it.
- Sourcing from a line-level source on a transaction column is blank if the source field is not on the sublist. Source from the body field when it lives there.
- Inline Text values come from code, defaults or sourcing and are not stored. They are read as HTML, so never put untrusted text in one.
- Formula custom fields recalculate when the record loads. A field referenced by a formula field cannot be edited inline.
- Global Search needs Store Value on, a supported type (Currency, Decimal, Email, Free-Form Text, Help, Hyperlink, Inline HTML, Integer, Percent, Phone, Text Area) and no search level of None.
- A transaction custom field is available in form customization for every transaction type regardless of Applies To, but it only shows where applied.
- New transactions created from another transaction copy the custom field value.
- Hiding a field on a form stops inline edits to it in saved search results.
- Do not put real field IDs, account IDs or internal IDs in shared files. Use `custbody_example`.
- Anything that changes production fields (deploy, Change ID, type change, mass update) stops and asks the user first.

## Output
1. **Field sheet:** label, category, script ID, type, list or record target, Store Value, mandatory, default, sourcing, Applies To, subtab, Display Type, access levels.
2. **Why** for each non-default choice (Store Value cleared, Hidden, Multiple Select).
3. **Search and SuiteQL note:** how to query it, and any limit that applies.
4. **SDF file(s)** from the templates, named `<scriptid>.xml`.
5. **Test plan:** create on each form, source test, role test, search column, one SuiteQL query.
6. **Not verified:** items for the user to check in their account.

## Example
Request: "We want the sales rep's email on every sales order, and it must not change on old orders when the rep's email changes."

Answer shape: a transaction body field `custbody_example_rep_email`, type Email Address, Store Value checked so the value is kept as it was when the order was created, Source List set to the Sales Rep field, Source From the Email field (types match, so no conversion error), Display Type Disabled so users cannot overwrite it, Applies To Sales only. Say plainly that already-saved orders keep their old value, and that a stored sourced value is not refreshed. Provide `templates/custbody_example.xml` with `bodysale` set to T. The sourcing elements (`sourcelist`, `sourcefrom`) are not explained on Oracle's XML page, so export the field from a UI-built copy to get their values, and list that as verify in your account.
