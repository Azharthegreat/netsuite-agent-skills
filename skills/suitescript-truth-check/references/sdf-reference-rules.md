# SDF reference rules: script objects, file paths and script ids

Rule ST012 checks the link between a script object in `Objects/` and the script file in
`FileCabinet/`. Rule ST013 checks custom module paths inside the scripts. Both run on files only. The
tool does not call SuiteCloud CLI and does not validate against an account.

Verify note: limits and prefixes below were read from the SDF custom object pages in the NetSuite Help
Center on 2026-11-13. Where a fact could not be confirmed there, this page says so. Verify against the
current SDF XML reference before you rely on a limit.

## Project layout the tool expects

```
project/
  src/
    manifest.xml
    deploy.xml
    FileCabinet/
      SuiteScripts/
        ue_set_memo.js
    Objects/
      customscript_ue_set_memo.xml
```

The tool looks for a folder that contains both `Objects` and `FileCabinet`, at the path you pass or up
to three levels below it. Projects that keep these two folders at the root (no `src`) work too. If you
pass a single `.js` file, the SDF rules do not run.

## How a script object points to its file

```xml
<usereventscript scriptid="customscript_ue_set_memo">
  <name>UE Set Memo</name>
  <notifyowner>T</notifyowner>
  <scriptfile>[/SuiteScripts/ue_set_memo.js]</scriptfile>
  <scriptdeployments>
    <scriptdeployment scriptid="customdeploy_ue_set_memo">
      <isdeployed>T</isdeployed>
      <loglevel>DEBUG</loglevel>
      <recordtype>SALESORDER</recordtype>
      <status>TESTING</status>
    </scriptdeployment>
  </scriptdeployments>
</usereventscript>
```

- `scriptfile` is a file reference: the File Cabinet path in square brackets, starting with a slash.
  The path is relative to `FileCabinet`, so `[/SuiteScripts/ue_set_memo.js]` is the file
  `FileCabinet/SuiteScripts/ue_set_memo.js`.
- The reference must point at a `.js` file.
- The root element names the script type. For a SuiteScript 2.x file it must agree with the
  `@NScriptType` in that file.
- The object's XML file name must match its `scriptid`: `customscript_ue_set_memo.xml`.

## SuiteScript 1.0 script objects

Projects imported from an account often mix 2.x and 1.0 scripts. A 1.0 script file has no JSDoc tags
and no `define` call, and its object names the entry functions in elements such as
`<beforeloadfunction>` or `<defaultfunction>`:

```xml
<usereventscript scriptid="customscript_legacy_ue">
  <name>Legacy UE</name>
  <beforeloadfunction>beforeLoad</beforeloadfunction>
  <scriptfile>[/SuiteScripts/legacy_ue.js]</scriptfile>
</usereventscript>
```

The tool treats a referenced file with no `define` or `require` call and no 2.x annotation as
SuiteScript 1.0. For such an object it still checks the `scriptfile` path, the ids and the file name.
It does not check the script type, and it never suggests adding `@NScriptType`: that tag would make
NetSuite validate a 1.0 file as 2.x. The inventory shows "SuiteScript 1.0 file, type not checked",
and the script file itself is listed under skipped files.

If the object has 1.0 function elements (any child element whose name ends in `function`) but the
file is a 2.x module without `@NScriptType`, the two disagree. The tool reports a warning and leaves
the decision to you.

## Why the tool insists on exact letter case

Windows and the default macOS file system ignore case, so `[/SuiteScripts/UE_Set_Memo.js]` appears to
resolve to `ue_set_memo.js` on a developer machine. The same project can then fail where names are
compared exactly: a Linux build agent, a case-sensitive volume, or a validation step that compares the
reference text with the project's file list. Agents make this mistake often, because they name the
file one way and write the reference from memory another way.

The tool does not claim to know how every NetSuite component compares file names. It enforces the one
spelling that is safe everywhere: the reference and the file name must match character for character.
It lists each folder and compares names itself, so the result is the same on Windows, macOS and Linux.

The same rule applies to custom module paths in `define` (ST013): `'./lib/Helper'` is reported when the
file on disk is `lib/helper.js`.

## Object files that do not parse

SDF reads every file under `Objects/` as XML. A file that is not well-formed (a closing tag that does
not match, a cut-off file) cannot be deployed, so the tool reports it as ST012 invalid with the line
from the XML parser and checks nothing else in that file. This applies to every XML file under
`Objects/`, including non-script objects. A file with a DOCTYPE or ENTITY declaration is not parsed
and gets a warning.

## Script id conventions

| Item | Rule in the tool | Source |
|---|---|---|
| Script object `scriptid` | Starts with `customscript` | SDF custom object pages list the `customscript_` prefix for script objects |
| Deployment `scriptid` | Starts with `customdeploy` | Script object pages list the `customdeploy_` prefix |
| Length | At most 40 characters, prefix included. Value in `rules.json` under `sdf.script_id_max_length` | Stated for the `scriptid` attribute in the script object XML reference. Verify for your object type and for deployments |
| Characters | Lowercase letters, digits and underscores. A violation is a warning, not invalid | Not stated on the pages read for this skill. NetSuite ids are conventionally lowercase. Verify |
| Object file name | Equals the `scriptid` plus `.xml` | Stated in the SDF custom object file structure topic |

Good ids are short and say what the script is: `customscript_ue_set_memo`, `customdeploy_ue_set_memo`.
With the 40 character limit and the 13 character `customscript_` prefix, 27 characters remain.

## Object types and the script type they pair with

| Root element in `Objects/*.xml` | `@NScriptType` in the file |
|---|---|
| `clientscript` | `ClientScript` |
| `usereventscript` | `UserEventScript` |
| `suitelet` | `Suitelet` |
| `restlet` | `Restlet` |
| `scheduledscript` | `ScheduledScript` |
| `mapreducescript` | `MapReduceScript` |
| `massupdatescript` | `MassUpdateScript` |
| `portlet` | `Portlet` |
| `workflowactionscript` | `WorkflowActionScript` |
| `bundleinstallationscript` | `BundleInstallationScript` |
| `sdfinstallationscript` | `SDFInstallationScript` |

Plug-in object types (`customglplugin`, `emailcaptureplugin` and others) and every non-script object
(`customrecordtype`, `workflow`, `savedsearch`) are ignored by the tool.

## What ST012 reports and how to fix it

| Finding | Fix |
|---|---|
| The path matches a file only when letter case is ignored | Copy the suggested path into `<scriptfile>`, or rename the file. Pick one spelling and use it in both places |
| No such file under FileCabinet | Create the file, correct the folder in the reference, or remove the object |
| The scriptfile must reference a .js file | Point it at the JavaScript file. For TypeScript projects reference the compiled output |
| Path not wrapped in square brackets | Write `[/SuiteScripts/file.js]` |
| The object is `<suitelet>` but the file declares `@NScriptType UserEventScript` | Decide which is right. Change the annotation, or recreate the object with the matching root element. Do not only rename the root element: each object type has its own fields |
| The referenced file has no `@NScriptType` | Reported only for a 2.x module (a file with `define`). Add the JSDoc header to the file. A library module cannot back a script object. A SuiteScript 1.0 file is accepted as it is |
| The object names SuiteScript 1.0 entry functions, but the file is a 2.x module | Decide which version the script is. For 2.x add `@NScriptType` and remove the function elements |
| The file is not well-formed XML | Fix the XML near the reported line |
| A script id must start with `customscript` (or `customdeploy`) | Rename the id, the XML file, and every reference to the id in other objects and in `deploy.xml` |
| The id is longer than the limit | Shorten it, then rename the XML file to match |
| The object file name must match its scriptid | Rename the file to `<scriptid>.xml` |

After renaming a script id, search the project for the old id. Other objects reference it as
`[scriptid=customscript_old_name]`, and the tool does not follow those references.

## What ST013 reports

| Dependency in `define` | Checked how |
|---|---|
| `./lib/helper`, `../shared/util` | Resolved from the script's folder, with and without `.js`. Missing file or wrong case is invalid |
| `/SuiteScripts/lib/helper` | Resolved from `FileCabinet` when the tool can find that folder. Wrong case is invalid. A file that is not found is unverified ("not found under FileCabinet in this project"), because it can exist in the account only |
| `/SuiteBundles/Bundle 12345/lib/helper`, `/SuiteApps/com.example.app/util.js`, `/.bundle/12345/lib/x` | Bundle and SuiteApp files are installed in the account, not in the project. Listed as not resolved, never a finding, unless the file is in the project with different letter case (unverified) |
| `/Templates/lib/x` when `FileCabinet` has no `Templates` folder | Listed as not resolved |
| `SuiteScripts/lib/helper`, `lodash`, names mapped by `@NAmdConfig` | Not judged |

An absolute path is a File Cabinet location, not a location in the project. A project usually holds
only part of the File Cabinet, so the tool reports an absolute path as invalid only when it finds the
file with different letter case.

## What the tool does not check in an SDF project

- `manifest.xml` dependencies and features.
- `deploy.xml` paths and whether a file is included in the deployment.
- Deployment fields such as `recordtype`, `status`, audience and execution context.
- References between objects (`[scriptid=...]`).
- Non-script objects, beyond whether the XML parses.
- The script type, entry functions and API usage of SuiteScript 1.0 scripts.
- Anything that needs the account: whether an id already exists, whether a record type is available,
  permissions, bundle or SuiteApp ownership.

Run SuiteCloud project validation against the account for those. A clean ST012 result means the
script objects and files agree with each other on disk. It does not mean the project will deploy.
