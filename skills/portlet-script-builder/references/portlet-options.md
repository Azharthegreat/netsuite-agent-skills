# Portlet options and limits

From Oracle's dashboard and portlet pages (see sources.md).

## Script, saved search or workbook

| Need | Use | Why |
|---|---|---|
| Rows from one saved search | Custom Search portlet | No code. Results update on page load, Refresh link, drill-down and optional inline editing. New, Edit, View links on each row |
| A chart, pivot or table from a workbook | Analytics portlet | Shows one workbook visualization. Up to 10 per dashboard. Set Up to choose the visualization |
| A report summary over a period | Report Snapshots portlet | Chart or list of a standard or custom report. Up to 10 |
| A headline number or trend | KPI Meter, KPI Scorecard, Key Performance Indicators, Trend Graphs | Built in |
| Quick links | Shortcuts or Links portlet | Built in |
| Records of one type | List portlet | Set Up picks record type and count |
| Mixed sources, custom columns, computed values, links to custom pages, a small form, HTML | Custom Portlet with a script | Needs code, costs time on every dashboard load |

## Limits from Oracle

| Item | Value |
|---|---|
| Usage units for a portlet script | 1,000 |
| Custom Portlets per dashboard | 6 |
| Custom Search portlets on the Home page | 6 |
| Analytics portlets per dashboard | 10 |
| Report Snapshots per dashboard | 10 |
| Custom Search columns, narrow side columns | 2 on one page, 4 on the portlet type table |
| Custom Search columns, center column | 7 on one page, 9 on the portlet type table |
| `portlet.refresh()` and `portlet.resize()` | no units, client scripts, form portlet |
| `addLine` align | 0 to 5 |

The two Oracle pages disagree on the Custom Search column counts. Check your own dashboard.

## Portlet members by type

| Type | Members |
|---|---|
| Simple Form | `addField`, `setSubmitButton`, `clientScriptFileId`, `clientScriptModulePath`, `title` |
| Inline HTML | `html`, `title` |
| Links and Indents | `addLine`, `title` |
| Simple List | `addColumn`, `addEditColumn`, `addRow`, `addRows`, `title` |

## render(params)

| Property | Type | Notes |
|---|---|---|
| `params.portlet` | Portlet | The object to fill |
| `params.column` | string | `"1"` left, `"2"` center, `"3"` right |
| `params.entity` | string | The selected customer id on a customer dashboard |

## Deployment steps

1. Upload the script file to the File Cabinet.
2. Create the script record. Set Portlet Type to match the script.
3. Create the deployment.
4. For a SuiteApp portlet check Dashboard SuiteApp. It cannot be cleared after saving. An icon, if used, must be SVG.
5. For a normal portlet, a user opens Personalize (or Personalize Dashboard in Settings), then Standard Content, then Custom Portlet, then Set Up and chooses the script.

## Why a portlet is missing from the setup list

| Check | Where |
|---|---|
| Portlet Type on the script record matches what the script does | Script record |
| A deployment exists, is Released or the status you expect, and is not limited to roles that exclude the user | Deployment |
| The script file path in the script record is the current file | Script record |
| `@NScriptType Portlet` and a `render` entry point in the return | Script file |
| The role may add a Custom Portlet to this dashboard | Personalize options |

## Performance checklist

- Load time before and after, measured on a real dashboard with the role that uses it.
- Row cap in the search loop. Return `false` from `each` to stop.
- Only the columns that are shown.
- No record loads, no loops of searches, no HTTP.
- Cache slow results for 300 seconds or more (`n-cache-usage`), and make sure the cached data is the same for every user who shares the key.
- A saved search can be sorted and limited at the search level. Do that instead of sorting in script.
