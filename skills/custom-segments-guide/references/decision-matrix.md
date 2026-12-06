# Segment, field, class, department, location or custom record

Facts come from the Oracle pages in `sources.md`. A cell marked (verify) is common NetSuite behaviour that the pages read for this skill did not state.

## Decision order

1. Is the value an existing organisational unit, a team, a business line already modelled as a class, or a physical site that holds stock? Use Department, Class or Location. Locations carry inventory (Multi-Location Inventory) and can restrict employees to their location's data.
2. Must it appear on the GL Impact page, split financial reports, or filter by subsidiary, class, department, location or another segment? Use a custom segment.
3. Is it a free-form or calculated attribute with no accounting role (a flag, a note, a reference code, a date)? Use a custom field.
4. Does each value need several attributes of its own, its own permissions, or child rows? Use a custom record (`custom-record-designer`).
5. Can one transaction carry several values at once? Multiple Select segment (no GL Impact, no columns) or a Multiple Select custom field.
6. Still unsure? Ask who will report on it. If the answer is "Finance, by period, on the P&L or balance sheet", it is a segment or a classification. If it is "Sales or Ops, in a saved search", a field is enough.

Never turn an existing class, department or location into something else because a segment is newer. Oracle has separate pages on converting classes to departments or locations: read them before touching live data.

## Comparison

| Attribute | Class / Department / Location | Custom segment | Custom field | Custom record |
|---|---|---|---|---|
| Feature to enable | one feature each, enabled before records exist | Custom Segments (SuiteCloud subtab) | none | none documented here |
| How many | no limit on classes or departments | no limit on segments stated | not covered in the pages read | not covered, 2,000,000,000 entries per type |
| Values | records you create | a value record per segment, created with the segment | typed or from a list or record | entries of the record |
| GL Impact page | standard accounting classifications (verify) | optional, chosen at creation, cannot be changed later | no GL Impact setting | not applicable |
| On header and lines | header, or per line when per-line preference is on | body field, transaction column, or both | body field or column field, separate objects | via fields |
| Mandatory | Make Classes, Departments or Locations Mandatory (accounting preferences) | Mandatory box on Validation and Defaulting | Mandatory box | Mandatory per field |
| Per-line control | Allow Per-Line preferences. Journals have extra options | apply to transaction columns. Not for Multiple Select | column field | not applicable |
| Subsidiary link (OneWorld) | associated with a subsidiary | associated with a subsidiary | not tied to one | not tied to one |
| Hierarchy | classes, departments and locations can have parents (verify) | values can be hierarchical | Show Hierarchy for a hierarchical list or record | Hierarchy setting |
| Filter values by other dimensions | no | by class, department, location, subsidiary and other segments | filtering on List/Record fields, not custom lists | not applicable |
| Default | default on records and forms (verify) | static, or dynamic with Source List | Default Value, Dynamic Default, Default Selection | per field |
| Multiple values | no | Multiple Select type with limits | Multiple Select type | child records |
| Permissions | role permissions on the record type (verify) | three levels: values, records, search and reporting | access level and search level per role, department or subsidiary | Access Type and role levels |
| Reports | standard | customized reports, filters and columns, financial report horizontal dimension | searches and custom reports | searches |
| SDF | records, not SDF objects (verify) | `customsegment` plus its `customrecordtype` | one object per category | `customrecordtype` |
| Can apply to custom lists | not applicable | no | not applicable | not applicable |

## Segment limits to quote

| Topic | Limit |
|---|---|
| ID | `cseg` prefix, 15 characters in Oracle's naming table. Cannot be changed after save |
| Label | cannot match another custom object or a classification |
| GL Impact | set at creation only |
| Multiple Select | no GL Impact, not on transaction columns, no dynamic defaulting, no multiple Multiple Select segments together |
| Budget records | cannot inactivate, delete or remove a segment applied to a budget record that has budget transactions |
| SDF | unified IDs only. Legacy segments can produce wrong value references on import |
| Closed periods | GL impacting values cannot be changed on transactions in a closed period |
| Where it can apply | transactions (including custom transaction types, Collect and Pay Tegata, vendor payments), transaction columns and custom transaction sublists, entities, CRM, items, advanced revenue recognition records, allocation schedule source and destination lines, budget import, multi-book accounting records (feature needed), custom record types, other custom segments |

Per-line classification behaviour (Oracle): header only applies one value to every line. Per line only shows the field on each line and none in the header. Both together needs a customized form, and both must be filled or both are cleared unless a mandatory preference applies. Tax and shipping lines use the header class if one is set.

## Questions to put to the user before building a segment

- Should Finance see it on the GL Impact page? (permanent answer)
- One value or several per record? (cannot combine with GL Impact if several)
- Which record types, and header, lines or both?
- Which existing dimension should filter its values, if any?
- Who maintains values and who only picks them?
- Is there an existing field, class or list that already carries this? If yes, migration is a separate plan.
