# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4387799288.html : SuiteScript 2.x Portlet Script Type (four types, deployment kinds, SDF and Copy to Account, N/portlet for form portlets)
- section_1515620357.html : SuiteScript 2.x Portlet Script Entry Points and API (render entry point, Portlet members)
- section_1515621462.html : SuiteScript 2.x Portlet Script Reference
- section_1515621634.html : Creating and Deploying a SuiteScript 2.1 Portlet Script (steps, Dashboard SuiteApp, SVG icon, parameters note)
- section_4407951965.html : render(params) entry point (params.portlet, params.column, params.entity)
- section_4671201924.html : Portlet Object (members by portlet type)
- section_4671258932.html : Portlet.addColumn(options)
- section_4671356858.html : Portlet.addRow(options)
- section_4671342323.html : Portlet.addRows(options) (found by search, summary only)
- section_4671382437.html : Portlet.addEditColumn(options)
- section_4671361504.html : Portlet.addLine(options)
- section_0509035029.html : Portlet Script Samples (form, HTML, links, list)
- section_4473510730.html : N/portlet Module (resize and refresh, client scripts, form portlet)
- section_N3351480.html : Script Type Usage Unit Limits (portlet 1,000 units)
- section_N577248.html : Portlet Types Table (Custom Portlet 6, Analytics 10, Report Snapshots 10, Custom Search columns)
- section_N690632.html : Displaying Saved Search Results in Dashboard Portlets (refresh, columns, six on Home)
- section_157072844224.html : SuiteScript 2.1 API Governance (portlet.refresh and portlet.resize rows)

## Not verified

- The Custom Search column counts. Section_N690632 says 2 in a narrow column and 7 in the center. Section_N577248 says 4 and 9. Check on your dashboard.
- Whether a portlet search runs with the viewing user's permissions or the deployment's settings. Oracle's pages read do not say. Test with a limited role.
- Governance cost of a saved search run inside `render`. Check Oracle's governance table for `search.create` and `run` and test with `getRemainingUsage()`.
- The full option lists of `addField`, `setSubmitButton` and `addRows`. Only `addRows.rows` came from a search summary.
- The N/portlet module support list. A search summary of the SuiteScript 2.x Modules page placed it under server scripts, while the module page says client scripts. This skill follows the module page.
- Behaviour of `Portlet.html` with `<script>` tags. Not covered in the pages read. Test before relying on inline scripts.
- Whether "Dashboard SuiteApp" is available for a non-SuiteApp account project. Not covered.
