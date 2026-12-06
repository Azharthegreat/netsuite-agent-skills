---
name: sca-ss2-service
description: Build a SuiteScript 2 (SS2) backend service for a SuiteCommerce or SCA extension: the hand-written Module.Service.ss file, a backend model, the frontend SCModel that calls it with Utils.getAbsoluteUrl(..., true), the manifest suitescript2 entry, login and record permission checks, and debugging when the service redirects to the homepage or activation fails. Use when a user says "add a SuiteScript 2 service to my extension", "SCA extension service .ss file", "frontend model cannot reach my service", "service returns the homepage", "Invalid define call on activation", or asks how a ServiceController differs from an SS2 service.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteCommerce extension: SuiteScript 2 service

The pain: an extension service is easy to get half right. The file is not a Suitelet, the SuiteScript 1 sample
code on most Oracle pages does not apply, the URL only exists after deploy and activation, the manifest key is
not the one the SS1 service uses, and a missing login check lets anonymous visitors read or write records. This
skill gives the file set, the wiring, the security checks and the debugging order.

## When to use
- A new backend endpoint for an extension that reads or writes NetSuite records (custom records, searches).
- A frontend model that must talk to that endpoint.
- Service requests return the homepage, a 404, an empty body, or activation fails with a `define` error.
- Not for the extension skeleton (use `sca-extension-scaffold`), deploy and activation order (use
  `sca-extension-deploy-checklist`), or standalone RESTlets and Suitelets (use `restlet-api-designer` or
  `suitelet-builder`).

## Service patterns in SuiteCommerce (do not mix them)
| | SuiteScript 2 service (this skill) | SuiteScript 1 service |
|---|---|---|
| Handler file | `<Module>.Service.ss`, written by hand | `<Module>.ServiceController.js`; the tools generate the `.ss` |
| Folder | `Modules/<Module>/SuiteScript2/` | `Modules/<Module>/SuiteScript/` |
| Entry | a `service(context)` function returned from `define` | `ServiceController.extend({ name, get, post, put, delete })` |
| Manifest | `suitescript2.files` | `ssp-libraries` plus `assets.services` |
| Frontend model | `<Module>.SS2Model.js` | `<Module>.Model.js` |
| `getAbsoluteUrl` | second argument `true` | omitted or `false` |

Oracle describes the `ServiceController` base class (with `handle()` and an `options` object) as the SuiteScript 1
architecture. SuiteScript 2 migrated core modules live in the product's `Backend/SC/` folder, and Oracle warns
that importing migrated core modules from an extension causes runtime errors. An extension's SS2 service is
therefore a plain SS2 module, not a `ServiceController` subclass (verify against the generated files of your release).

## Workflow
1. Confirm prerequisites. Extension Developer Tools 2020.1 or later (earlier tools lack the `SuiteScript2` file
   type). Oracle: "SuiteScript 2.1 is not currently supported for Commerce website development" (Use SuiteScript
   With Your Extension); use `@NApiVersion 2.x`.
   The SuiteScript 2 SSP application must be deployed to the website domain (Oracle's extension tutorial
   points to the SuiteAnswers topic "Link Your Commerce Applications to a Domain"). Without it, service requests
   redirect to the homepage. Verify in your account.
2. Create the module with `gulp extension:create-module` (or use the baseline module). Check that the tools
   generated `SuiteScript2/<Module>.Service.ss` and `JavaScript/<Module>.SS2Model.js`. The tools do not create
   a backend model.
3. Design before code: record type (placeholder `customrecord_example`), the verbs the service supports, who may
   call it (anonymous, any logged-in customer, one role), and which records a caller may touch.
4. Write the backend model in the same `SuiteScript2/` folder as the service (Oracle: keep each backend model next
   to its service). One plain object, one method per HTTP verb, no `request` or `response` objects inside business
   logic. Use `templates/Acme.Example.Model.js`.
5. Write the service from `templates/Acme.Example.Service.ss`: login check, `switch` on `context.request.method`,
   call the model, `JSON.stringify` the result, `context.response.write` it. Never put `@NScriptType` in a `.ss` file
   (Oracle: not allowed in `.ss` or `.ssp` files).
6. Edit the frontend model. Keep the generated `SS2Model.js`, set `urlRoot` to
   `Utils.getAbsoluteUrl(getExtensionAssetsPath('Modules/<Module>/SuiteScript2/<Module>.Service.ss'), true)`
   (see `templates/Acme.Example.SS2Model.js`). Do not hardcode the deployed path. One service needs one model,
   so copy and rename the model for each extra service.
7. Register the files. Run `gulp extension:update-manifest` and check `manifest.json`
   (`templates/manifest.suitescript2.snippet.json`). The `suitescript2.files` array lists the backend model and
   the `.ss`. Remove any SS2 file from `javascript` and `ssp-libraries`, otherwise activation fails. If the tools
   ask for a file type for an SS2 file, choose None. Review the manifest diff and run `gulp validate`.
8. Permissions. In the account, give the roles that call the service access to the custom record (Oracle's
   tutorial grants the Customer Center role Full level on its record, with customers limited to records they
   own). In code, check the caller and filter by owner (rules below). Do this before any production deploy.
9. Test on a sandbox or development domain only. Backend code cannot run on the local server, but the local
   frontend calls the live service once deployed and activated. STOP and ask before `gulp extension:deploy` and
   before activating (see `sca-extension-deploy-checklist`).
10. Verify as three callers: logged-out, logged-in test customer, and a second test customer who must not see
    the first customer's records. Use the browser Network panel (XHR) to read the service URL and response.
11. Hand off with the debugging notes for anything that still fails.

## Rules
- The `.ss` module must `return { service: <function> }` (any function name). Oracle's tutorial uses
  `context.request.method` for the verb and `context.response.write` for output; verbs arrive in upper case
  (`GET`, `POST`, `PUT`, `DELETE`). Always stringify objects, or the client receives `[object Object]`.
- Models are plain objects whose method names match the verbs by convention only. Keep the method names the same
  in the service `switch` and the model.
- `@NModuleScope Public` on the service and `TargetAccount` on the model follow Oracle's tutorial. They are not
  strictly required.
- A POST body is a string. Parse it with `JSON.parse(context.request.body)` inside a `try` and return an error
  object for bad input. Validate required fields and types before touching a record.
- Login check: Oracle's tutorial calls `runtime.getCurrentUser()` and accepts the request only when `id > 0`
  (anonymous visitors have id 0) and the role is not 17, which it names as the Shopper role. Treat that role number
  as "verify in your account". A failed check writes an error object and never calls the model.
- Ownership: set the owner field from `runtime.getCurrentUser().id` on create, and filter every search, load,
  update and delete by that owner. Never trust an owner or record id sent by the browser alone. The tutorial's
  search filters by owner and returns one object for one result, an array otherwise, because a frontend model
  cannot take an array (adapt this to your model).
- Public data services (no login) must be read-only and must not return fields a shopper should not see.
- Commerce APIs (the SuiteScript 1 Commerce API) are not available to SuiteScript 2.x SSP applications. The
  `N/commerce` modules are designed for them (verify the module you need for your release).
- Catch errors in the service, log with `N/log` (`log.error({ title, details })`), and return a generic message.
  Where `.ss` logs appear for a Commerce SSP application: verify in your account.
- Time limit: Oracle lists 300 seconds for a SuiteScript Server Pages (SSP) application, after which
  SSS_TIME_LIMIT_EXCEEDED stops it. Usage unit limits for SSP applications are not covered on the pages read.
  Keep searches bounded (`getRange` with an explicit range) and verify in your account.
- Deploying an existing version number overwrites its files. Bump `version` for each release.
- Services cannot be tested before deploy and activation, so test only on a sandbox or development domain.

## Debugging order
1. Request returns the homepage or a redirect: SS2 SSP application not deployed to that domain, or the extension
   is not activated. Check Extension Manager, then the domain's application list.
2. Activation fails with `Invalid define call, define should only be called once per module`: an SS2 file is in
   `javascript` or `ssp-libraries`. Move it to `suitescript2`, select None for file type, redeploy.
3. Service file 404 after activation: the `urlRoot` path does not match the manifest path or the file was not listed
   in `suitescript2.files`. Compare the two strings character by character, including case.
4. Response is `[object Object]` or empty: missing `JSON.stringify`, or the `switch` has no case for the verb.
5. Works logged in, fails logged out (or the reverse): the login check or the role's record permission.
6. Anything else: reproduce with the browser Network panel, read the response body, then read the service logs.
7. Do not retry activation in a loop; read the activation log and fix the manifest.

## Output
- Files created or changed (service, backend model, frontend model, manifest diff) and commands run.
- A permission table: role, record, level, caller states tested (logged out, owner, other customer).
- Test evidence per verb and caller, from the browser Network panel.
- A list of anything not verified (log location, role ids, governance, release-specific differences).

## Example
Request: "Let logged-in customers save a delivery note per order from the order history page."
Answer shape: confirm release and that the SS2 SSP application is on the sandbox domain; create module
`DeliveryNote`; backend model on `customrecord_example_note` with owner and order id fields; service with
`isLoggedIn()` and the four verbs; `SS2Model` with `urlRoot` ending in `, true)`; `update-manifest`; `suitescript2`
lists the model and the `.ss`; Customer Center role gets the record permission; stop and ask before deploy; test
as two customers and logged out; report which checks passed and that role 17 and the log location were not
confirmed.
