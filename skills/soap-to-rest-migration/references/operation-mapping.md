# SOAP operation to REST operation

Source: Oracle's "SOAP Web Services to REST Web Services Upgrade Guide" operation table, read on the date the skill was
written. Oracle states that the guide "is updated with additional enhancements as greater parity of REST with SOAP web
services is achieved", so re-read it. The third column adds the practical alternative where Oracle gives none.

| SOAP operation | REST operation (Oracle) | Notes and alternative |
|---|---|---|
| `add` | `POST` | Returns 204 and a `Location` header, no body. |
| `addList` | Batch operations | Up to 100 records, async, sequential by default. |
| `attach`, `detach` | Attach and Detach operations | `POST .../!attach/<type>/<id>` and `!detach`. Only contacts and files are supported. |
| `changeEmail`, `changePassword` | none | Login by user credentials is not supported in REST. |
| `checkAsyncStatus` | `GET` on the async service | `GET /services/rest/async/v1/job/<id>`. |
| `delete` | `DELETE` | |
| `deleteList` | Batch operations | `DELETE ...?ids=1,2` (async). |
| `get` | `GET` | `fields` and `expandSubResources` shape the response. |
| `getAccountGovernanceInfo` | GovernanceLimits operation | |
| `getAll` | `GET` | Collection paging, or SuiteQL for lookup-type data. |
| `getAsyncResult` | none | Use the async service: job, task, `task/<id>/result`. |
| `getBudgetExchangeRate` | Budget Exchange Rate | |
| `getCurrencyRate` | `GET` | Send `GET` for a specific currency rate record. |
| `getCustomizationId` | none | Use the metadata catalog (`metadata-catalog`). |
| `getDataCenterUrls` | none | REST uses account-specific domains only. |
| `getDeleted` | SuiteQL queries | Oracle says to use SuiteQL for deleted-record information. |
| `getIntegrationGovernanceInfo` | GovernanceLimits operation | |
| `getItemAvailability` | none | Oracle: send a `GET` for a specific record. For stock by location use SuiteQL on inventory tables. |
| `getList` | `GET` | Retrieves records of one type. Batch retrieve: `GET ...?expandRecords=true&ids=1,2,eid:X`. |
| `getPostingTransactionSummary` | none | Oracle points to financial reports in the UI. For automation, SuiteQL on posting lines or a RESTlet. |
| `getSavedSearch` | "Using Saved Search in REST Web Services" | Page not read. Another Oracle table says saved search is not supported and datasets are. (verify in your account) |
| `getSelectValue` | `selectOptions` operation | |
| `getServerTime` | `serverTime` operation | |
| `initialize`, `initializeList` | Create-form operation | For transforms (order to invoice) see Oracle's "Transforming Records". (verify in your account) |
| `search` | `GET` | `q` filter on body fields, ids and links only. Columns and joins need SuiteQL or a dataset. |
| `searchMoreWithId` | none | Use collection paging (`limit`, `offset`, `hasMore`). |
| `update` | `PATCH` | Omitted fields stay as they are. |
| `updateList` | Batch operations | `PATCH` on the collection, `id` or `externalId` per item. |
| `updateInviteeStatus` | `PATCH` | `PATCH` for the specific record. |
| `updateInviteeStatusList` | none | List operations are not supported here. Update calendar events one at a time. |
| `upsert` | `PUT` | `PUT .../<type>/eid:<externalId>`. |
| `upsertList` | Batch operations | `PUT` on the collection. |

## Gaps in one place
- No user-credential login or password and email changes.
- No `getPostingTransactionSummary` equivalent.
- No saved-search call that is confirmed to work the way SOAP's did. Use SuiteQL, a dataset
  (`GET /services/rest/query/v1/dataset/<datasetName>/result`) or a RESTlet that runs the search.
- Attach and detach cover contacts and files only.
- Records that exist only in SOAP, and legacy tax records. Oracle's comparison page lists them. At the time of writing
  that included Note, Landed Cost, Time, Budget and several support, group and project records. The list moves each
  release. (verify in your account)
- Custom sublists are not available in REST, and translation sublists cannot be read or written.
- Some legacy SOAP behaviours will not be exposed at all.

## Alternatives, in order of preference
1. REST record operation, including batch, when the record is supported.
2. SuiteQL over REST for reads that need columns, joins, filters on non-body fields or deleted records.
3. A dataset result for a reusable, permissioned query defined in the UI.
4. A RESTlet for logic REST cannot express (multi-record transactions, custom validation, search features SuiteQL
   lacks). Mind the 5,000 unit RESTlet governance limit and give it its own role.
5. SuiteAnalytics Connect (ODBC or JDBC) for bulk reads beyond SuiteQL's 100,000 result ceiling.
