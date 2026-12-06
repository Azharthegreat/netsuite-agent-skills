# catalog.json: format, coverage and how to extend it

`scripts/catalog.json` is the list of names the checker treats as real. It is plain data written by
the skill author from the SuiteScript 2.1 module reference in the NetSuite Help Center. It is not an
Oracle file, it is not generated from an account, and it can lag a release. The checker prints its
release and date in every report header.

- Release it was checked against: **NetSuite 2026.2** (field `release`)
- Date of the check: **2026-11-13** (field `checked_date`)
- Rule: a name that was not confirmed in the documentation is left out. A missing name produces
  `unverified`, never a guess.

## Top level

| Key | Type | Meaning |
|---|---|---|
| `schema_version` | number | Format version of this file |
| `catalog_version` | string | Version of the data. Raise it when you edit the file |
| `release` | string | NetSuite release the data was checked against. Printed in reports |
| `checked_date` | string | ISO date of that check. Printed in reports |
| `source` | string | Where the data came from |
| `notes` | list | Free text for readers |
| `unlisted_prefixes` | list | Module families the catalog does not list (`N/commerce/`). A path with one of these prefixes is unverified, never invalid |
| `modules` | object | One entry per `N/` module, keyed by the exact path |
| `objects` | object | Member lists for objects returned by factory calls, keyed by `module.Object` |

## A module entry

Abbreviated from the real file:

```json
"N/search": {
  "side": "both",
  "complete": true,
  "methods": ["create", "createColumn", "createFilter", "createSetting", "delete", "duplicates",
              "global", "load", "lookupFields"],
  "properties": [],
  "objects": ["Column", "Filter", "Page", "PagedData", "PageRange", "Result", "ResultSet", "Search",
              "Setting"],
  "promise": ["create", "delete", "duplicates", "global", "load", "lookupFields"],
  "returns": { "create": "search.Search", "load": "search.Search" },
  "enums": {
    "Sort": { "complete": true, "values": ["ASC", "DESC", "NONE"] }
  }
}
```

| Key | Meaning | Effect in the checker |
|---|---|---|
| `side` | `client`, `server`, `both` or `verify` | ST004. `verify` never produces a finding |
| `complete` | `true` when the full member table of the module was transcribed | Unknown member is invalid when true, unverified when false |
| `methods`, `properties`, `objects` | Names that can follow the module alias | ST002 |
| `promise` | Methods that have a `.promise` form | `alias.method.promise` on a method not listed is unverified |
| `returns` | Factory method to object type | Starts object tracking for ST010 and ST011 |
| `enums` | Enum name to `{complete, values}` | ST003 |
| `note` | Free text | Not used by the checker |
| `deprecated` | Free text | Loading the module gives an unverified warning with this text |

An enum entry has its own `complete` flag. `values: []` means the enum is known by name only, and any
value under it is reported once per file as unverified.

## An object entry

```json
"search.Search": {
  "complete": true,
  "methods": ["run", "runPaged", "save"],
  "properties": ["columns", "filterExpression", "filters", "id", "isPublic", "packageId", "searchId",
                 "searchType", "settings", "title"],
  "promise": ["runPaged", "save"],
  "returns": { "run": "search.ResultSet", "runPaged": "search.PagedData" }
}
```

`returns` lets tracking continue through a chain: `search.create(...)` gives a `search.Search`, `.run()`
on it gives a `search.ResultSet`. Unknown names on an object are always unverified, unless the name is
in the 1.0 table in `rules.json` (`legacy_object_methods`), in which case it is invalid.

Object member lists start from the members table on the object's help page. That table can omit a
method that has its own help page. `Record.moveLine(options)` is one: it is documented on its own
page (client and server scripts) and has no row in the `N/record` members table. It was added on
2026-11-13. When an unverified object method turns out to have its own help page, add it the same way.

## Coverage in this version

Full member lists (24 modules): `N/cache`, `N/config`, `N/crypto`, `N/currency`, `N/currentRecord`,
`N/email`, `N/encode`, `N/error`, `N/file`, `N/format`, `N/http`, `N/https`, `N/log`, `N/record`,
`N/redirect`, `N/runtime`, `N/search`, `N/transaction`, `N/ui/dialog`, `N/ui/message`,
`N/ui/serverWidget`, `N/url`, `N/workflow`, `N/xml`.

Partial (4 modules, unknown members are unverified): `N/query`, `N/render`, `N/task`, `N/util`.

Name and side only (27 modules, members not checked): `N/action`, `N/auth`, `N/certificateControl`,
`N/compress`, `N/crypto/certificate`, `N/crypto/random`, `N/dataset`, `N/datasetLink`,
`N/documentCapture`, `N/format/i18n`, `N/https/clientCertificate`, `N/keyControl`, `N/llm`,
`N/machineTranslation`, `N/manufacturing/productionCharges`, `N/pgp`, `N/piremoval`, `N/plugin`,
`N/portlet`, `N/recordContext`, `N/scriptTypes/restlet`, `N/sftp`, `N/sso`, `N/suiteAppInfo`,
`N/task/accounting/recognition`, `N/translation`, `N/workbook`.

Sides set to `verify` on purpose:

| Module | Why |
|---|---|
| `N/error` | The module page lists its members as server scripts. The tool does not fail a client script on it without a check in the account |
| `N/ui/message` | Documented as client scripts, but server scripts load it for `message.Type` when calling `Form.addPageInitMessage` |
| `N/crypto/random`, `N/manufacturing/productionCharges`, `N/sso`, `N/datasetLink` | The modules table gives a conditional side or none |

Enum value lists:

| Enum | Values | Flag |
|---|---|---|
| `search.Operator` | 38 | complete |
| `search.Sort`, `search.Summary` | 3, 6 | complete |
| `search.Type` | 341 | partial |
| `record.Type` | 281 | partial |
| `runtime.EnvType` | 4 | complete |
| `runtime.ContextType` | 38 | partial |
| `format.Type` | 44 | partial |
| `file.Encoding` | 8 | complete |
| `file.Type` | 41 | partial |
| `url.HostType` | 5 | complete |
| `cache.Scope` | 3 | complete |
| `config.Type` | 10 | partial |
| `https.Method` | 5 | partial (another help page mentions PATCH) |
| `render.PrintMode`, `render.DataSource` | 3, 4 | complete |
| `task.TaskType`, `task.TaskStatus` | 10, 4 | complete |
| `message.Type` | 4 | complete |
| `serverWidget.FieldType` | 25 | complete |
| `serverWidget.FieldDisplayType`, `FieldLayoutType`, `FieldBreakType`, `SublistType` | 7, 7, 3, 4 | complete |
| `serverWidget.SublistDisplayType` | 3 | partial |

The long record and search type lists are partial on purpose. They change with features and releases,
so an unknown value there is reported as unverified with the closest listed value. One case is
invalid even on a partial list: a value that equals a listed value once underscores and letter case
are ignored (`SALESORDER` against `SALES_ORDER`).

Objects with member lists: `record.Record`, `currentRecord.CurrentRecord`, `search.Search`,
`search.ResultSet`, `search.PagedData`, `search.Page`, `runtime.Script`, `runtime.Session`,
`runtime.User`, `file.File`, `cache.Cache`, `http.ClientResponse` (shared by `N/http` and `N/https`),
`render.TemplateRenderer`, `serverWidget.Form`.

## How to extend the catalog

Add only what you have read on the official help page for the module, object or enum. Then:

1. **A missing member on a listed module.** Add the name to `methods` or `properties`. If the help
   lists a `.promise` form, add the name to `promise` too.
2. **Values for an enum known by name only.** Fill `values`. Set `complete` to `true` only if you
   copied the whole table from the enum's page.
3. **A module known by name only.** Fill `methods`, `properties`, `objects` and `enums` from the
   module's member table. Set `complete` to `true` only if you transcribed every row. Check the
   "Supported Script Types" text and correct `side` if needed.
4. **A new module.** Add a new key with the exact documented path. Every module needs `side` and
   `complete`. Start with `"complete": false` and empty lists if you only know the name.
5. **A new tracked object.** Add it under `objects`, then point a factory at it through the module's
   `returns`. Use the documented return type, for example `"getCache": "cache.Cache"`.
6. Update `catalog_version`. If you rechecked the whole file against a newer release, update `release`
   and `checked_date` as well. If you added a few names, leave them and mention the additions in
   `notes` with the date.
7. Run `python -B -m unittest discover -s tests -v`. `tests/test_catalog.py` checks for duplicate
   modules, missing `side` or `complete` flags, duplicate members, and `returns` that point at
   missing objects.

Keep a project-specific catalog out of the skill folder if you prefer: copy `catalog.json`, edit the
copy, and pass it with `--catalog path/to/catalog.json`.

### A custom need: stricter or looser checks

- To make the tool strict about `record.Type`, set its `complete` flag to `true` after you have
  compared the list with the `record.Type` help page for your release.
- To stop a module from being side checked, set its `side` to `verify`.
- To silence unverified findings for a module you use every day, catalog it. Do not set `complete`
  to `true` on a list you did not transcribe in full: that turns real names into false "invalid"
  results.

## rules.json in brief

`scripts/rules.json` holds what is not module data:

| Key | Used by |
|---|---|
| `api_versions`, `module_scopes`, `annotation_tags` | ST006 |
| `script_types` (side, entry points, SDF object type, required keys) | ST004, ST005, ST012 |
| `entry_point_hints`, `member_hints`, `enum_hints` | Better suggestions for names agents invent often |
| `generic_entry_point_names` | Names such as `get` or `run` that are too common to prove a script type |
| `nlapi_map` | ST007 suggestions |
| `legacy_object_methods` | ST010: 1.0 method name to 2.x name, per object type |
| `context_record_properties` | Properties of a function parameter that are treated as records (`newRecord`, `oldRecord`, `currentRecord`) |
| `context_record_parameter_names` | Parameter names treated as records on their own (`newRecord`, `oldRecord`) |
| `global_modules` | Modules that are also global objects (`N/log` as `log`, `N/util` as `util`). ST009 does not call an unbound use of them invalid |
| `standard_mode_factories`, `dynamic_mode_methods` | ST011 |
| `sdf` | ST012 prefixes and the script id length limit. `account_folders` lists the File Cabinet folders whose files are installed in the account (ST013) |
| `limits` | File size cap, line length cap, suggestion cutoff |

Both files are validated when the tool starts. A wrong inner type (for example a number in a
`methods` list, or `entry_points` that is not a list or `null`) stops the run with exit code 3 and a
message that names the key.

Entry point sets, annotation values and the SDF limits carry a verify note in the file. Read
`entry-points.md` and `sdf-reference-rules.md` before changing them.
