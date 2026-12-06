# Custom field categories, types and SDF objects

Source pages are in `sources.md`.

## Categories

| Category (UI) | Applies to | ID prefix | Limit | SDF object | Root tag prefix in `scriptid` |
|---|---|---|---|---|---|
| Custom Entity Fields | Relationship and employee records: customers, vendors, employees, contacts, partners, groups | `custentity` | 30 | `entitycustomfield` | `custentity_` |
| Custom Item Fields | Item records (inventory, non-inventory, service, other charge, group, kit, assembly) | `custitem` | 30 | `itemcustomfield` | `custitem_` |
| Custom CRM Fields | Activity, marketing and support records: tasks, events, calls, campaigns, cases | `custevent` | 30 | `crmcustomfield` | `custevent_` |
| Custom Transaction Body Fields | Header of a transaction | `custbody` | 30 | `transactionbodycustomfield` | `custbody_` |
| Custom Transaction Line Fields | Line columns of a transaction | `custcol` | 30 | `transactioncolumncustomfield` | `custcol_` |
| Custom Transaction Item Options | Line items of a transaction, tied to an item type | `custcol` | 30 | `itemoptioncustomfield` | `custcol_` |
| Custom Item Number Fields | Serial and lot numbered inventory records | `custitemnumber` | 30 | `itemnumbercustomfield` | `custitemnumber_` |
| Other Custom Fields | Custom records and other records without their own category (classes, departments, locations, campaign events) | `custrecord` | 30 | `othercustomfield` | `custrecord_` |
| Other Sublist Fields | Columns of a custom sublist | `custrecord` | 30 | not covered here | |

Oracle's Custom Object File Structure page lists `othercustomfield` with the prefix `customrecord_`, while the Other Record Fields page says the script ID must start with `custrecord_`. Follow the field page: `custrecord_`. Fields inside a `customrecordtype` also use `custrecord_`.

An SDF script ID must equal the XML file name, and the file lives in the project Objects folder.

## Types and limits (UI type, SDF `fieldtype`)

| Type | SDF value | Limit or note |
|---|---|---|
| Check Box | `CHECKBOX` | |
| Currency | `CURRENCY` | up to 15 digits and 15 decimals |
| Date | `DATE` | follows the date format in General Preferences |
| Date/Time | `DATETIMETZ` | stored to the second. SuiteScript `addField` type is `datetimetz` |
| Decimal Number | `FLOAT` | 20 digit input, larger numbers are rounded down |
| Document | `DOCUMENT` | users need File Cabinet access |
| Email Address | `EMAIL` | 254 characters |
| Free-Form Text | `TEXT` | 300 characters |
| Help | `HELP` | 999 characters, display only, not stored |
| Hyperlink | `URL` | 999 characters. Link text up to 10 characters. Start with http://, https:// or ftp:// |
| Image | `IMAGE` | shown at 250 px maximum width. bmp, gif, jpg, jpeg, pjpg, pjpeg, png, tiff, tif |
| Inline HTML | `INLINEHTML` | 4000 bytes, no label, not for DOM changes or custom scripting on forms |
| Integer Number | `INTEGER` | about 20 digits. Saved searches show 13 characters, use a Formula (Text) for 14 or more |
| List/Record | `SELECT` | list, record or public saved search. Needs `selectrecordtype` |
| Long Text | `CLOBTEXT` | 1,000,000 characters in the UI, 100,000 with SuiteScript |
| Multiple Select | `MULTISELECT` | saved search results show up to 4,000 characters. Needs `selectrecordtype` |
| Password | `PASSWORD` | up to 15 characters |
| Percent | `PERCENT` | % added automatically. Oracle says integers 0 to 100, and Minimum and Maximum Value can widen it |
| Phone Number | `PHONE` | 32 characters |
| Rich Text | `RICHTEXT` | 1,000,000 characters |
| Text Area | `TEXTAREA` | 4,000 characters |
| Time of Day | `TIMEOFDAY` | |
| URL Fragment | not in the SDF value list read | 200 characters. Verify in your account |
| Entity | created as List/Record with type Entity | contact, customer, employee, group, other name, partner, vendor |

Oracle's type page says limits are for English text, and that non-English text can lower them. The SDF value list has 22 entries: CHECKBOX, CLOBTEXT, CURRENCY, DATE, DATETIMETZ, DOCUMENT, EMAIL, FLOAT, HELP, IMAGE, INLINEHTML, INTEGER, MULTISELECT, PASSWORD, PERCENT, PHONE, RICHTEXT, SELECT, TEXT, TEXTAREA, TIMEOFDAY, URL.

## Record type numbers for `selectrecordtype`

Negative integers identify standard records. Documented in Oracle's SDF pages: `-4` Employee, `-101` Class, `-102` Department, `-103` Location, `-117` Subsidiary, `-112` Account. A custom record or list is referenced as `[scriptid=customrecord_example]`. Other numbers: look them up before use, do not guess.

## Applies-to flags

| Object | Flags (T or F) |
|---|---|
| `entitycustomfield` | `appliestocontact`, `appliestocustomer`, `appliestoemployee`, `appliestogenericrsrc`, `appliestogroup`, `appliestoothername`, `appliestopartner`, `appliestopricelist`, `appliestoproject`, `appliestoprojecttemplate`, `appliestostatement`, `appliestovendor`, `appliestowebsite` |
| `itemcustomfield` | `appliestogroup`, `appliestoinventory`, `appliestokit`, `appliestononinventory`, `appliestoothercharge`, `appliestopricelist`, `appliestoservice`, `appliestospecificitems`, `appliestosubplan`, plus `itemsubtype` (`BOTH`, `PURCHASE`, `SALE`) |
| `crmcustomfield` | `appliesperkeyword`, `appliestocampaign`, `appliestocase`, `appliestoevent`, `appliestophonecall`, `appliestoprojecttask`, `appliestoresourceallocation`, `appliestotask` |
| `transactionbodycustomfield` | `bodypurchase`, `bodysale`, `bodyopportunity`, `bodyjournal`, `bodyexpensereport`, `bodyitemreceipt`, `bodyitemfulfillment`, `bodyitemfulfillmentorder`, `bodystore`, `bodycustomerpayment`, `bodydeposit`, `bodydepositapplication`, `bodyinventoryadjustment`, `bodyitemreceiptorder`, `bodyothertransaction`, `bodypickingticket`, `bodyprintflag`, `bodyprintpackingslip`, `bodyprintstatement`, `bodytransferorder`, `bodyvendorpayment` |
| `transactioncolumncustomfield` | `colexpense`, `colexpensereport`, `colpurchase`, `colsale`, `colitemfulfillment`, `colitemfulfillmentorder`, `colpackingslip`, `colpickingticket`, `colreturnform`, `colitemreceipt`, `colitemreceiptorder`, `colopportunity`, `coltime`, `coljournal`, `colinventoryadjustment`, `coltransferorder`, `colkititem`, `colstore`, `colstorehidden`, `colstorewithgroups`, `colgrouponinvoices`, `colprintflag` |
| `othercustomfield` | `rectype` (a negative record number). Oracle's example uses `-290` for Charge |

Oracle's item page uses `appliestoservice` (not `appliestoserviceitem`). The CRM page does not document `appliestocalendarevent`, `appliestosolution` or `appliestoissue`: verify in your account before using them. If `appliestoinventory` appears in a project, reference the INVENTORY feature in the manifest.

## Common elements (SDF)

| Element | Notes |
|---|---|
| `label`, `fieldtype` | required |
| `selectrecordtype` | required only for `SELECT` and `MULTISELECT` |
| `storevalue` | `T` or `F` |
| `displaytype` | `NORMAL` in samples. Oracle's UI lists Normal, Disabled, Inline Text, Hidden. Verify the exact SDF value for each in your account |
| `ismandatory`, `defaultvalue`, `defaultchecked`, `defaultselection`, `dynamicdefault` | defaults and validation |
| `minvalue`, `maxvalue`, `maxlength` | validation |
| `help`, `description`, `subtab`, `showinlist`, `displaywidth`, `displayheight` | display |
| `globalsearch` | `T` only with `storevalue` T, a supported type, and no `searchlevel` of 0 |
| `accesslevel`, `searchlevel`, `roleaccesses` | `accesslevel` 0 None, 1 View, 2 Edit. `searchlevel` 0 None, 1 Run, 2 Edit |
| `sourcelist`, `sourcefrom`, `sourcefilterby` | present in Oracle's samples, values not explained. Export a UI-built field to see them |
| `customfieldfilters` | each filter needs `fldfilter` (a standard field on the target record). Not for custom lists |
| `isparent`, `parentsubtab`, `onparentdelete` | `isparent` only for `SELECT`. `onparentdelete` is Allow Delete of List/Record Values (`SET_NULL` in Oracle's body field page, `NO_ACTION` or `_SET_NULL_` in the other record page: verify in your account) |

Typical subtab values from Oracle's samples: `TRANSACTIONMAIN` (body), `ENTITYRELATIONSHIPS` (entity), `ITEMMAIN` (item), `CRMSYSTEMINFORMATION` (CRM).

Oracle's pages for item and column fields contain typos in their long samples (an unclosed `fldfilterval`). Use the corrected form: `<fldfilterval>value</fldfilterval>`.

## Display Type behaviour (UI)

| Display Type | Behaviour |
|---|---|
| Normal | Editable. Supports code, defaulting, sourcing |
| Disabled | Not editable. Supports code, defaulting, sourcing. A required field cannot be disabled without a default |
| Inline Text | Informational. Values from code, defaults or sourcing, not stored with the transaction, read as HTML. Not available for List/Record or Check Box in custom code, or for transaction line fields |
| Hidden | Not shown, still searchable and reportable. Needs custom code or a default. Not available for custom forms. Only User Event, scheduled and Suitelet scripts can set it. Hiding is not security, values remain in the page source |

## Store Value (Oracle decision table)

| Store Value | Use when | Behaviour |
|---|---|---|
| Checked | The field keeps its first evaluated default | Saved, not updated when related values change |
| Cleared | The field must follow a dynamic default or related values | Reevaluated on page load and save, tags substituted each time |

Clear it for a formula such as Remaining Credit so it recalculates each view. Keep it checked to preserve a sourced value, such as the phone number at the time an order was created.

## Search and query availability

| Topic | What Oracle says |
|---|---|
| Unstored formula field in search | If Store Value is cleared, the field is not available in search results, including lists based on saved searches |
| Subtab and forms | Saved searches require the field to be on a form and subtab that displays the form |
| Access levels | Level for Search/Reporting None blocks Global Search. An access level also applies when the field is used by online forms, mail merge, sourcing and formula fields |
| SuiteQL names | The ID from the ID field. Renaming a field does not change the ID. Queries are not case sensitive |
| Find custom field IDs | `SELECT column_name, table_name, remarks FROM oa_columns WHERE column_name LIKE 'CUST%' AND table_name = 'TRANSACTION'` (Oracle's example) |
| Multiple Select | Mapping table `map_<source_recordtype>_<multiple_select_field_id>` with columns `MapOne` (source record ID) and `MapTwo` (value ID) |
| Subtab data | A SuiteQL query on a custom transaction body field does not return data from its corresponding UI subtabs |

Not covered by the pages read: whether every stored custom field of every category is exposed in SuiteQL. Verify in your account.
