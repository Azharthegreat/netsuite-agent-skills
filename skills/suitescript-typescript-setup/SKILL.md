---
name: suitescript-typescript-setup
description: Sets up TypeScript for SuiteScript 2.1 in an SDF (SuiteCloud) project. Covers the community typings package @hitc/netsuite-types, a tsconfig that emits AMD, keeping the @NApiVersion and @NScriptType annotation block intact, compiling into src/FileCabinet/SuiteScripts, named exports for entry points, and the TypeScript 7 change that removes AMD output. Use when asked to "write SuiteScript in TypeScript", "get type checking for N/record", "tsconfig for NetSuite", or when compiled TypeScript uploads with a missing script type or "must implement a script type function" error.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteScript TypeScript Setup

NetSuite runs plain JavaScript in AMD form: a JSDoc block with `@NApiVersion` and `@NScriptType`, one `define()` call, and a returned object of entry points. TypeScript gives you checked field ids, typed `context` objects and refactoring, but only if the compiled file still looks exactly like that. Most failed setups produce a file that type-checks and then fails on upload: the annotation block moved, the entry points sit under `default`, or the module format is not AMD.

## When to use
- A new SDF project will use TypeScript, or an existing JavaScript project is being converted.
- The editor shows `Cannot find module 'N/record'`.
- A compiled script is rejected with `MISSING_SCRIPT_TYPE`, `FAILED_TO_VALIDATE_SCRIPT_FILE`, `MULTIPLE_DEFINE_CALLS` or `SCRIPT_OF_API_VERSION_20_MUST_IMPLEMENT_A_SCRIPT_TYPE_INTERFACE`.
- TypeScript was upgraded and AMD output stopped working.

## Workflow
1. **Inspect first.** Read `package.json`, any `tsconfig.json`, the SDF layout (`src/FileCabinet/SuiteScripts`, `src/Objects`, `manifest.xml`) and `node --version`. Note the installed `typescript` major version, because the config differs for 5/6 and 7.
2. **Pick the typings.** `@hitc/netsuite-types` is a community package (not Oracle's). The registry described it as "TypeScript typings for SuiteScript 2.1" at version 2026.2.11 when this skill was written. Install with `npm install --save-dev typescript @hitc/netsuite-types` (ask the user first). Alternatives exist (`@btonasse/suitescript-types`, `@types/suitescript`), which this skill did not verify. Typings are not the platform: a method can exist in the typings and not in your account, or the reverse.
3. **Choose a source and output layout.** Source in `src/TypeScripts/`, output into `src/FileCabinet/SuiteScripts/`. Use `rootDir` and `outDir` so the folder tree is mirrored, which keeps File Cabinet paths stable. Do not use `outFile`: bundling puts several `define` calls in one file, which NetSuite rejects (`MULTIPLE_DEFINE_CALLS`).
4. **Write `tsconfig.json`** from `templates/tsconfig.json`: `module: amd`, a `paths` map for `N` and `N/*` to the typings, `removeComments: false`. On TypeScript 6 add `ignoreDeprecations: "6.0"`. On TypeScript 7, AMD output is gone: use `templates/tsconfig.ts7.json` for type checking only and build with SWC (`templates/swcrc`, `npm install --save-dev @swc/cli @swc/core`, and `--strip-leading-paths` on the `swc` command so the output tree is not nested). Leave SWC comment handling at its default: `jsc.preserveAllComments: true` moves the annotation block inside `define`. Pin TypeScript 5 with `npm install --save-dev typescript@5` if you want the simple route.
5. **Write the script** from `templates/ue_example.ts`: annotation block first, `import type` for `N/types`, namespace imports for modules, named exports for entry points.
6. **Build and inspect the output.** Run `npx tsc`. Open the compiled `.js` and confirm: the JSDoc block is above `define(`, there is one `define`, the dependency array lists `'N/record'` style ids, and the entry points are on the returned/exported object by name.
7. **Check the typings against the platform.** For each module API you used, confirm it on Oracle's page (see `suitescript-truth-check`). Use `// @ts-expect-error` with a comment where the typings lag, not `any` across the file.
8. **Deploy only after approval.** Compile, validate, then deploy to a sandbox first (see `sdf-deploy-preflight`). Ask the user before any `suitecloud project:deploy` or File Cabinet upload.
9. **Decide whether compiled JS is committed.** Either commit it (deploy works from a clean clone) or gitignore it and build in CI before deploy. State the choice. Never hand-edit the compiled file.

## Rules
- Annotation block: every uploaded entry point file needs `@NApiVersion` and `@NScriptType` in a `/** ... */` block. Valid `@NApiVersion` values are 2.0, 2.x, 2.X and 2.1. `2.x` resolves to 2.0, so write `2.1` for 2.1 behaviour.
- Once a file is attached to a script record you cannot change its `@NApiVersion` or `@NScriptType` (`CANNOT_CHANGE_API_VERSION`, `THE_FILE_IS_USED_AS_SCRIPT_TYPE_1_CANNOT_BE_CHANGED_TO_2`). Create a new file and a new script record instead.
- Entry points must be named exports, for example `export const beforeSubmit = ...`. `export default { beforeSubmit }` puts them under a `default` property and NetSuite will not find them (typings README).
- Import NetSuite modules as namespaces: `import * as record from 'N/record'`. The modules have no default export, and a default import fails at runtime with `importInterop: "none"` (typings README).
- `N/types` exists only in the typings. Use `import type`, so it never reaches the `define` dependency list.
- `paths` is for the type checker only. The emitted `define` still names `'N/record'`, which NetSuite resolves at runtime.
- Babel can emit AMD too, but the typings README says it moves the `@NApiVersion` block inside `define`. That breaks validation unless a plugin fixes it.
- The compiler adds `require` and `exports` to the AMD dependency list for modules that use them. Upload one compiled file to a sandbox and confirm it validates before converting the whole project (verify in your account).
- Pick `target` from the ES features SuiteScript 2.1 supports, not from the newest the compiler offers. The typings README uses `es2023` and links its own compatibility table. Verify against Oracle's SuiteScript 2.1 pages for your account.
- Keep custom modules typed too: custom module files take `@NApiVersion` and `@NModuleScope` and no `@NScriptType`.
- Do not put account ids, real script ids with company names or real hostnames in tsconfig, scripts or docs. Use placeholders such as `customscript_example_ue`.

## Output
1. `package.json` devDependencies and scripts (`build`, `typecheck`).
2. `tsconfig.json` (and `.swcrc` on TypeScript 7), with the TypeScript major version it was written for.
3. One converted or example script and its compiled output, with the annotation block confirmed above `define`.
4. The layout used and whether compiled files are committed.
5. Anything not verified, including whether the compiled file was uploaded to a sandbox.

## Example
Request: "Convert ue_order_check.js to TypeScript. TypeScript is version 5."

Answer shape: keep the file name, add `src/TypeScripts/ue_order_check.ts`, install the typings, copy the TypeScript 5 config with `outDir` set to `src/FileCabinet/SuiteScripts`, type the entry point as `EntryPoints.UserEvent.beforeSubmit`, switch to `export const beforeSubmit`, build, and diff the compiled file against the old JavaScript. Report that the script record still points at the same File Cabinet path, so no new script record is needed, and that the sandbox upload was or was not run.
