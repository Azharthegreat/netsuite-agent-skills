# Custom record type: UI setting to SDF element

Source: Oracle Help Center pages listed in `sources.md`. Where the UI label and the SDF element name are not paired by Oracle, the mapping is inferred from the names and marked (inferred). Confirm those in your account by importing an existing record type and comparing its XML.

## Name, display and numbering

| UI label | SDF element | SDF default | Notes |
|---|---|---|---|
| Name | `recordname` | required | 40 characters |
| ID | `scriptid` attribute | `customrecord_...` | SDF reference says up to 40, naming table says 28: keep the whole ID within 28 |
| Description | `description` | empty | |
| Owner | not in the sample | | Only the owner can modify the type |
| Include Name Field | `includename` | T | Off means entries are numbered automatically |
| Show ID | `showid` | F | Shows the internal ID, which does not indicate entry order |
| Show Creation Date, On Record / On List | `showcreationdate` / `showcreationdateonlist` | F | |
| Show Last Modified, On Record / On List | `showlastmodified` / `showlastmodifiedonlist` | F | |
| Show Owner, On Record / On List / Allow Change | `showowner` / `showowneronlist` / `showownerallowchange` | F | Allow Change needs the owner shown on the entry |
| Numbering: Enable | `enablenumbering` | F | Cannot be removed from records once numbers are assigned |
| Prefix / Suffix | `numberingprefix` / `numberingsuffix` | empty | |
| Minimum Digits | `numberingmindigits` | empty | 0 to 20. 5 gives 00001 |
| Initial Number | `numberinginit` | empty | First number used |
| Allow Override | `allownumberingoverride` | F | Lets a user type a number when editing |

Oracle's autonumbering sample: prefix `rec_num_`, suffix `_sandbox`, 5 digits, initial 1 gives `rec_num_00001_sandbox`.

## Permissions and UI

| UI label | SDF element | SDF default | Notes |
|---|---|---|---|
| Access Type: Require Custom Record Entries Permission | `accesstype` = `CUSTRECORDENTRYPERM` | this value | Grant on the role: Permissions > Lists > Custom Record Entries |
| Access Type: Use Permission List | `accesstype` = `USEPERMISSIONLIST` | | Define `permissions` on the type. Roles: Permissions > Custom Records |
| Access Type: No Permission Required for Internal Roles | `accesstype` = `NONENEEDED` | | Pairing of label and value is by order in Oracle's lists: verify in your account |
| External Roles Access | `externalrolepermissionlevel` (inferred) | `NONE` | Only visible with `NONENEEDED` |
| Unauthenticated Users Access | `publicpermissionlevel` (inferred) | `NONE` | Only visible with `NONENEEDED` |
| Allow UI Access | `allowuiaccess` | T | Off disables Mobile Access, Quick Search, Quick Add, Include in Search Menu |
| Allow Mobile Access | `allowmobileaccess` | F | Not available when UI access is off |
| Allow Attachments | `allowattachments` | T | Adds a File Cabinet subtab |
| Show Notes | `shownotes` | T | |
| Enable Mail Merge | `enablemailmerge` | F | Manifest feature MAILMERGE |

`permissions` structure (Oracle, Custom Record Type Object Permissions):

| Tag | Values |
|---|---|
| `permittedrole` | standard role ID, or `[scriptid=customrole_example]` for a custom role |
| `permittedlevel` | `NONE`, `VIEW`, `CREATE`, `EDIT`, `FULL` |
| `restriction` | `VIEWANDEDIT` (view or edit only records they or their subordinates created), `EDIT` (view all, edit only those) |

If a custom record type and a custom role in the same project reference each other, their levels and restrictions must match in both objects, otherwise the project cannot be deployed. When deploying to an account, permissions defined in both the project and the account are overwritten by the XML, and permissions only in the account are left alone.

## Search and edit

| UI label | SDF element | SDF default | Notes |
|---|---|---|---|
| Allow Quick Search | `allowquicksearch` | F | Needs Allow UI Access |
| Allow Quick Add | `allowquickadd` | T | Needs Allow UI Access. Fields also have their own Allow Quick Add, default off |
| Include in Global Search | `enablekeywords` (inferred) | T | |
| Include in Search Menu | `includeinsearchmenu` | T | Also removes the type from Ask Oracle record searches. Not a security control |
| Enable System Notes | `enablesystemnotes` | T | |
| Enable Optimistic Locking | `enableoptimisticlocking` | T | Oracle recommends it. UI default is on for types created in 2012.2 and later |
| Enable Inline Editing | `enabledle` (inferred) | T | Needs the Inline Editing feature. Reference says manifest feature EXTREMELIST |
| Enable Name Translation | `enablenametranslation` | F | Manifest feature MULTILANGUAGE |
| Hierarchy | `hierarchical` | F | Hierarchy between records of this type |
| Inactive | `isinactive` | F | |

## Child record settings

Oracle's UI page renamed the old "Allow Inline Editing" box to Allow Child Record Editing because it is unrelated to the Inline Editing feature. The SDF element `allowinlineediting` most likely carries that child setting (inferred). Do not confuse it with `enabledle`.

| UI label | SDF element | SDF default | Notes |
|---|---|---|---|
| Records are Ordered | `isordered` | F | Reordering needs at least Edit on the child type |
| Show Remove Link | `allowinlinedetaching` (inferred) | F in the reference, T in the sample | Removing a link separates the child, it does not delete it |
| Allow Child Record Editing | `allowinlineediting` (inferred) | F | Only available when Show Remove Link is checked |
| Allow Delete | `allowinlinedeleting` (inferred) | F | Only available when Allow Child Record Editing is checked |

Behaviour: with the parent in Edit mode, Remove deletes the child. With the parent in View mode, Remove only removes the relationship. Delete needs Full on the child type. Children cannot be edited or deleted in parents with more than 10,000 child lines.

## Child field in SDF

The child points at the parent with a custom field inside `customrecordcustomfields`:

| Element | Value |
|---|---|
| `fieldtype` | `SELECT` (`isparent` is available only for `SELECT`) |
| `selectrecordtype` | `[scriptid=customrecord_example_parent]` |
| `isparent` | `T` |
| `parentsubtab` | the subtab on the parent that shows the child list. Oracle's example uses the standard `CRMMESSAGE` for a Call record. For a custom parent verify the value in your account by importing a UI-built field |

Role-based access by category: set `rolerestrict` to `T`, `fieldtype` to `SELECT`, and `selectrecordtype` to one of `-4` Employee, `-101` Class, `-102` Department, `-103` Location, `-117` Subsidiary.

## Elements not documented on the pages used

`usepermissions`, `numberingcurrentnumber`, `parentchild`: not described in the Oracle pages read for this skill. Do not write them from memory.
