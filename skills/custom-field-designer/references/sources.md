# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_N2829580.html : Creating a Custom Field (settings, Store Value, Global Search, Matrix Items)
- section_N2842731.html : Field Type Descriptions for Custom Fields (types and limits)
- section_N2827140.html : Custom Field Types (the nine categories)
- section_N2830711.html : Setting Validation and Defaulting Properties (Mandatory, defaults, dynamic defaults, Minimum and Maximum)
- section_N2830238.html : Setting Display Options for Custom Fields (Display Type values, Hidden warning)
- section_N2830027.html : Assigning Custom Fields to Specific Record Types (Applies To rules)
- article_1024121621.html : Setting Sourcing and Filtering Criteria for a Custom Field (limitations)
- bridgehead_1487762215.html : Setting the Store Value Field (decision table)
- section_N2832369.html : Creating Formula Fields (Store Value and search results)
- article_164312261929.html : Record Types and Fields in SuiteQL (naming, oa_columns, multiselect mapping)
- section_156257796125.html : SuiteQL Limitations and Exceptions (custom transaction body field subtab data)
- article_162428958352.html : Conventions for Naming Custom Objects (prefixes and limits)
- subsect_1537555588.html : SDF Custom Object File Structure (object tags and prefixes)
- section_157307210395.html : Custom Entity Fields as XML Definitions
- section_157322812969.html : Custom Item Fields as XML Definitions
- section_157133551436.html : Custom CRM Fields as XML Definitions
- section_157257878030.html : Custom Transaction Body Fields as XML Definitions
- section_157618146490.html : Custom Transaction Line Fields as XML Definitions
- section_156598344417.html : Custom Other Record Fields as XML Definitions
- SDFxml_2791641793.html : generic_customfield_fieldtype (the 22 field type values)
- section_N3448524.html : Custom Field Security (SOAP access levels and a warning for old endpoints)

## Not verified

- `displaytype` SDF values other than `NORMAL`.
- The values of `sourcelist`, `sourcefrom` and `sourcefilterby`. Oracle's pages show the elements without explaining them.
- The SDF value for the URL Fragment type, and the SDF page for `itemoptioncustomfield` and `itemnumbercustomfield` (found in the object list, not read in full).
- Which Applies To check boxes exist for each record in the UI. Oracle's page does not list them.
- Whether every stored custom field of every category is returned by SuiteQL, and how an unstored field behaves there. Only the formula field search statement is documented.
- The reported entity field behaviour that Store Value must be on for the field to appear through an API (a third party report, not Oracle).
- `onparentdelete` values: Oracle's pages differ between `SET_NULL`, `NO_ACTION` and `_SET_NULL_`.
- Maximum number of custom fields per record. Not covered in the pages read.
