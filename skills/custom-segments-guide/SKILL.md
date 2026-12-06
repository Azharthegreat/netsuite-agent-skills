---
name: custom-segments-guide
description: Decides between a NetSuite custom segment, a custom field, a class, department or location, or a custom record, and designs the segment when one is right. Covers GL Impact (set once, cannot change), Application and Sourcing (Applies To), filtering by other classifications, mandatory and default values, three permission levels, Multiple Select limits, reporting, ID rules and the SDF customsegment object. Use when someone asks "custom segment or custom field", "class or department or segment", "custom segment GL impact", "cseg field", "multiple select segment", or needs customsegment XML.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# Custom Segments Guide

"We need to track this on every sale" gets answered with a custom field, a class, a department or a segment depending on who is asked. The wrong choice shows up months later: a field that cannot appear on the GL Impact page, a segment created with GL Impact switched on that nobody can switch off, a class abused as a region while the real classes are lost. This skill makes the choice with named criteria, then designs the segment so its permanent settings are decided on purpose.

## When to use
- A new way to slice transactions, entities, items or records is requested.
- Someone proposes reusing Class, Department or Location for something new.
- A segment exists and its GL Impact, filtering, mandatory, default or permission behaviour is unclear.
- `customsegment` XML has to be written, or a segment has to be moved between accounts.

Not for: a plain data attribute (`custom-field-designer`) or a table of records with many columns (`custom-record-designer`).

## Workflow
1. **Ask the six questions.** Must the value appear on the GL Impact page or in financial reports? Is it on the transaction header, the lines, or both? Which record types need it (transactions, entities, items, CRM, custom records)? Is it one value or several? Must its values depend on subsidiary, class, department, location or another segment? Who may create values, set them and report on them?
2. **Walk the decision order** in `references/decision-matrix.md`. In short: an existing organisational unit, site or inventory location stays a class, department or location. A new dimension that reports on financials or must show on GL Impact is a custom segment. A plain attribute with no accounting role is a custom field. An entity with several attributes of its own is a custom record. Say which option won and why the others lost.
3. **If a segment, fix the permanent choices first.** Label (cannot match another custom object or a classification). ID (`cseg` prefix, 15 character limit in Oracle's naming table, cannot be changed after save). GL Impact (cannot be changed after the segment is created). Type: List/Record (one value) or Multiple Select (several values, with limits below). Get a yes from the user on GL Impact and Type before building.
4. **Application and Sourcing.** Choose the transactions, transaction columns, entities, CRM records, items, custom records and other record types where it applies. A segment can also be applied to another custom segment. It cannot be applied to custom lists. Use Source List for dynamic defaulting across record types, which Multiple Select does not support.
5. **Filtering, mandatory, defaults.** Filtered by (classifications that limit the values), Set Filters per classification, Dependent Segments (segments that filter on this one), Mandatory and Default Selection on Validation and Defaulting, Display Type (Normal, Disabled, Hidden).
6. **Permissions.** Three levels: Value Management Access Level (create and edit values), Record Access Level (view and set on records), Search/Reporting Access Level. Set them per role. The Administrator role, or Create, Edit or Full on the Custom Segments permission, is needed to create a segment.
7. **GL Impact checks, if on.** Apply the segment to a transaction type or column, otherwise the setting does nothing. Decide whether the line field is shown. Closed periods block changes to GL impacting values.
8. **Reporting and search.** Segments can be filters and columns in customized standard reports and a horizontal dimension in financial reports. In searches and SDF the field uses the unified segment script ID. Check the saved searches and the integrations that must read it: verify in your account for SuiteQL column names.
9. **SDF.** Use `templates/` for the pair of objects (the segment and its value record). Only segments with unified IDs are supported in SDF. Deploy to a sandbox first and ask before any production deploy.
10. **Roll out.** New values apply to new data. Plan a backfill for existing records and ask before any mass update in production.

## Rules
- Custom Segments is a feature to enable (Setup > Company > Enable Features, SuiteCloud subtab). Classes, departments and locations are separate features, each enabled before its records exist.
- Oracle states no limit on the number of custom segments, and no documented limit on values per segment. A community answer says the practical limit depends on several factors and large value counts affect performance: test with your volume.
- GL Impact shows values saved on transactions on the GL Impact page. It has no effect until the segment is applied to a transaction type or column. Anyone who can create a segment can switch it on.
- If the body and line fields both exist and the line field is hidden, NetSuite uses the body value for the line. If the line field is visible, the body value is not copied. On transformations a visible line field can end up blank.
- A segment with GL impact cannot be deleted or uninstalled from a SuiteApp project after it is deployed.
- Multiple Select segments: no GL Impact, cannot be applied to transaction columns, no dynamic defaulting, and several Multiple Select segments together are not supported.
- If a segment is applied to a budget record and budget transactions exist, it cannot be made inactive, deleted or removed from the budget record, and the feature cannot be disabled.
- Creating a segment creates a custom record type with the same name that holds the values. In SDF the pair travels together.
- A hidden segment is not secured: values stay in the page source and only User Event, scheduled and Suitelet scripts can set a Hidden one.
- OneWorld: classes, departments, locations and custom segments are associated with a subsidiary, and that decides the values a record can pick.
- If both header and per-line classifications are used, mandatory preferences apply at both levels. Set per-line options at Setup > Accounting > Accounting Preferences.
- Do not put real segment IDs, role names or value names in shared files. Use `cseg_ex_region`.

## Output
1. **Decision memo:** the question list answered, the option chosen, the options rejected and the reasons.
2. **Segment sheet** (if chosen): label, ID, type, GL Impact yes or no with the user's confirmation, applications, filtering, mandatory, default, permissions per role, display order.
3. **Reporting and search notes:** which reports, searches and integrations need changes.
4. **SDF files:** the segment and its value record.
5. **Rollout plan:** sandbox deploy, values load, backfill, test cases (create, edit, GL Impact page, report column, role test).
6. **Not verified:** anything the user must confirm in their account.

## Example
Request: "Finance wants a Region on every invoice and credit memo, reportable on the P&L, plus a Sales Channel tag for marketing that only some orders need."

Answer shape: Region is a custom segment, List/Record, GL Impact on (confirmed with the user as permanent), applied to the invoice and credit memo transaction types and to the Customer entity, mandatory on transactions with a dynamic default sourced from the customer, filtered by subsidiary if OneWorld. Sales Channel is a custom field on the sales order body with a custom list, because nothing needs it on the GL. Not Location, if Locations already stand for inventory sites and reusing them for regions would mix two meanings. Flag the SuiteQL column name for the segment as verify in your account.
