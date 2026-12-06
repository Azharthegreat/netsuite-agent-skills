# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4503568059.html : Entry Point Script Validation Error Reference (INVALID_API_VERSION, MISSING_SCRIPT_TYPE, MULTIPLE_DEFINE_CALLS, CANNOT_CHANGE_API_VERSION, FAILED_TO_VALIDATE_SCRIPT_FILE, WRONG_SCRIPT_TYPE, and the script type interface errors)
- chapter_4387175355.html : SuiteScript 2.x JSDoc Validation (comment blocks, required tags, 2028.2 deadline for moving 1.0 and 2.0 annotations to 2.1)
- bridgehead_4387808822.html : SuiteScript 2.1 JSDoc Tags
- section_1510274310.html : SuiteScript 2.x Anatomy of a Script
- section_1510274299.html : SuiteScript 2.x Anatomy of a Custom Module Script
- section_158755248128.html : Differences Between SuiteScript 2.0 and SuiteScript 2.1

Package and community sources:

- https://unpkg.com/@hitc/netsuite-types/README.md : install, TypeScript 5/6 AMD config, TypeScript 7 plus SWC route (`@swc/cli` and `@swc/core`, `.swcrc` with no `preserveAllComments`, which would move the `@NApiVersion` block inside `define`; build with `--strip-leading-paths`), named exports, namespace imports, `import type` for N/types, Babel annotation problem
- https://swc.rs/docs/usage/cli : `--strip-leading-paths` removes the leading source directory from output paths
- https://registry.npmjs.org/@hitc/netsuite-types/latest : version 2026.2.11, description "TypeScript typings for SuiteScript 2.1"
- https://github.com/mattplant/netsuite-typescript-sdf : example SDF layout (src/TypeScripts, src/Objects, compiled output into src/FileCabinet/SuiteScripts)
- https://blogs.oracle.com/developers/getting-started-with-suitescript-21-typescript-and-the-suitecloud-development-framework-sdf : Oracle developer blog on the same setup. The page returned HTTP 403 to the fetch tool, so only its search snippet was seen (outDir into src/FileCabinet/SuiteScripts, module amd).

## Not verified

- The blog post body. Read it yourself before copying any setting from it.
- That `require` and `exports` in a TypeScript AMD `define` dependency list pass NetSuite validation. The typings README documents this build, but verify in your account with one sandbox upload.
- Whether the JSDoc block survives compilation for your exact TypeScript and SWC versions. Check the emitted file. The template leaves SWC comment handling at its default, as the typings README says.
- The right `target` value. The README links its own compatibility table for SuiteScript 2.1 and uses es2023. Check Oracle's supported ECMAScript list for your account.
- The alternatives `@btonasse/suitescript-types` and `@types/suitescript`. Seen in search results only.
- `@hitc/netsuite-types` accuracy for each method. It is community maintained, not Oracle's.
- The `.swcrc` shape for your SWC version beyond the two documented settings (`module.type` amd, `importInterop` none).
