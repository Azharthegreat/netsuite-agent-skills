# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4732448748.html : Custom Segments Overview (enable feature, similar to classes and departments)
- section_4313464596.html : Benefits of Custom Segments (reports, hierarchical values, filtering, multi-select)
- section_4313465979.html : Creating a Custom Segment (fields, subtabs, permissions, ID and GL Impact are permanent)
- section_4384305776.html : Applying a Custom Segment to Record Types (where it can apply, restrictions)
- bridgehead_4373926611.html : Limitations of the Multiple Select Custom Segment Type
- section_4385199949.html : Configuring GL Impact for a Custom Segment Overview (closed periods, permanent setting)
- bridgehead_4384307564.html : GL Impact for Custom Segments
- subsect_1024085558.html : GL Impact and Hidden Custom Segment Fields (hidden line copies body value)
- section_162569931666.html : Custom Segment Object Structure (SDF elements and samples)
- section_1537133424.html : Custom Segments as XML Definitions (unified IDs only)
- article_162428958352.html : Conventions for Naming Custom Objects (`cseg` prefix, 15 characters)
- section_N261486.html : Classifications Overview (departments, classes, locations, subsidiaries)
- section_N261602.html : Departments and Classes Overview (no limit on count)
- section_N263024.html : Locations Overview (inventory, employee restriction)
- section_N265988.html : Using Per-Line Classifications (header, line, both, preferences)

## Not verified

- A maximum number of values per segment, or of segments with GL Impact. Oracle's pages state none. A community answer says no single number exists.
- Whether the `cseg` prefix counts toward the 15 character limit.
- SuiteQL and SuiteAnalytics Connect column names for custom segments. Oracle's Creating a Custom Segment page says SuiteAnalytics Connect does not use the unified ID. Check your account.
- Whether classes, departments and locations can be parents of other values, how they are defaulted on forms, and which role permissions govern them. Common behaviour, not on the pages read.
- Whether a custom record type tied to a segment loses its Permissions subtab. Reported by search summaries of Oracle pages, not read in full here.
- The exact contents of `filteredby` and of the value record's `instances` in a real export. The samples are Oracle's. Import a UI-built segment to confirm. The `customsegment` element on the value record type is documented in the customrecordtype reference, but its exact use here is not shown in the pages read.
- The "Set Filters" and Dependent Segments configuration steps, which the pages read mention but do not detail.
