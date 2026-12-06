# Ways to delete many records

## 1. Standard Mass Update delete
Path: Lists > Mass Update > Mass Updates, expand the category in the Action column, click the delete.
Deletes available (Oracle): Delete Cases, Delete Events, Delete Files, Delete Phone Calls, Delete Reports, Delete Tasks, Delete Web Site Redirects. Availability depends on features and roles. Custom records have no delete in the list read.
Steps: Criteria subtab, Preview, clear Apply for any row to keep, Perform Update.
Needs: the Mass Updates permission and the type's permission level (Delete Cases needs Cases - Full, Delete Events needs Events - Full, Delete Files needs Documents and Files - Edit, Delete Phone Calls and Delete Tasks need Tasks - Edit, Delete Reports needs owner or Administrator, Delete Web Site Redirects needs Set Up Web Site - Full).
Notes: Oracle's page states no limit on the number of records. A community report describes a transaction mass delete stopping at 1,000 records. Check the counts after the run. For the behaviour of mass updates in general (one at a time, no stop once started), see `mass-update-script-builder`.

## 2. Mass Update script (SuiteScript 2.1)
A script of type Mass Update runs when a user clicks Perform Update on the Preview Results page. Its `each(params)` entry point is called per record, with `params.type` (string) and `params.id` (number). It cannot be started from another script. Oracle suggests a scheduled or Map/Reduce script when timing matters. See `mass-update-script-builder`. A Mass Update script lets you apply a custom delete after Preview, but it still cannot be stopped once started.

## 3. Map/Reduce script (template in `../templates/mr-mass-delete.js`)
Use for large sets, retries and a per-record log. Delete one record per map call. `record.delete` costs 20 units for a transaction, 4 for a custom record, 10 for others. Rehearse with the dry run parameter checked. See `suitescript-mapreduce-builder` for yielding, concurrency and unit limits.

## 4. REST DELETE on a collection
`DELETE .../services/rest/record/v1/<type>?ids=1,2` with `Prefer: respond-async`. Up to 100 records per batch request. Submission returns HTTP 202, then check each task result. Limits depend on your account. See `restlet-api-designer` for custom endpoints and `external-id-strategy` for the batch rules.

## 5. One at a time from the UI
Open the record, Edit, Actions, Delete. From a list with inline editing and permission, hover the New column and choose Delete Record (transactions). Fine for under a few dozen records.

## Choosing
- The type is in the standard list: Mass Update delete, after Preview.
- Anything else, or more than a few thousand: Map/Reduce with a dry run.
- Other system already owns the data and talks to NetSuite by REST: REST batch delete, with the same dry-run discipline in the caller.
