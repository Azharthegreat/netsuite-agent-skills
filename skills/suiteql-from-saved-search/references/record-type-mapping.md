# Record type to SuiteQL table mapping

Tags: [O] Oracle Help Center, [T] Tim Dietrich's SuiteQL articles, [C] CData's published schema for the
NetSuite SuiteQL tables (a third-party copy of the record schema, which can lag a release).
Column lists show the columns this skill relies on, not the whole table. Confirm any column in your
account's Records Catalog or with a one-row probe such as `SELECT TOP 1 * FROM item`, because accounts
differ by feature and role.
Do not depend on the casing of names in results. Oracle's limitations page says casing can change
after a release and that aliases come back lowercase from `runSuiteQL`.

## Search record type to table

| Saved search type | Base table | Add when needed | Notes |
|---|---|---|---|
| Transaction (header only) | `transaction` | | `type` holds codes such as `SalesOrd`, `PurchOrd`, `VendBill` [T], `CustInvc`. List yours with `SELECT DISTINCT type FROM transaction`. |
| Transaction with item or expense lines | `transaction` | `transactionline` on `transactionline.transaction = transaction.id` | Filter `mainline`, `taxline` as the search did [O]. |
| Transaction with GL impact or open balance | `transaction` | `transactionaccountingline` on `.transaction = transaction.id` | `posting`, `amountunpaid`, `paymentamountunused` [T]. Journal entries have no item lines, so use this table [T]. |
| Customer | `customer` | `employee` for sales rep | |
| Vendor | `vendor` | | |
| Employee | `employee` | `employee` again for supervisor | |
| Contact | `contact` | | |
| Entity (any of the above) | `entity` | | [T] joins `Entity.ID = Transaction.Entity`. |
| Item | `item` | `inventoryitemlocations` for per-location stock | `itemtype` values such as `InvtPart`, `Kit`, `Assembly`, `TaxItem` appear in forum examples. List yours with `SELECT DISTINCT itemtype FROM item`. |
| Account | `account` | | |
| Accounting period | `accountingperiod` | | |
| Subsidiary, Location, Department, Class | `subsidiary`, `location`, `department`, `classification` | | Class is `classification`. |
| Role | `role` | `employeerolesforsearch`, `rolepermissions` | [T] |
| Support case | `supportcase` | | Needs the Support feature. |
| System notes | `systemnote` | | Large table, always filter by date [O says avoid system notes in searches]. |
| File | `file` | | |
| Script deployment | `scriptdeployment` | | Use `BUILTIN.DF(script)` to show the script name without a join. |
| Custom record type definition | `customrecordtype` | | |
| Custom record | the record's script id, for example `customrecord_example` | | Custom fields keep their `custrecord_` ids. Verify the table name in the Records Catalog. |

## Tables and columns

### transaction [T][C]
`id`, `tranid`, `trandate` (Date), `type`, `status`, `entity`, `employee`, `createddate` (Datetime),
`lastmodifieddate` (Datetime), `posting` ('T'/'F'), `voided` ('T'/'F'), `duedate`, `foreigntotal`,
`foreignamountpaid`, `foreignamountunpaid`, `currency`, `postingperiod`, `memo`, `otherrefnum`, `terms`,
`externalid`, `shipdate`, `closedate`, `abbrevtype`, `source`.
Not listed on `transaction` in [C]: `subsidiary` (it is on `transactionline`), `createdfrom`
(it is on `transactionline`). Verify in your account before relying on either.

### transactionline [C][O]
`id`, `transaction`, `uniquekey`, `linesequencenumber`, `mainline`, `taxline`, `iscogs`, `isclosed`,
`item`, `itemtype`, `quantity`, `quantitybilled`, `quantitycommitted`, `quantityshiprecv`, `rate`,
`netamount`, `foreignamount`, `memo`, `location`, `department`, `class`, `subsidiary`, `entity`,
`createdfrom`, `expenseaccount`, `transactionlinetype`.
Flags: `mainline` is the header row, `taxline` a tax entry, `iscogs` a cost of goods sold entry.
Oracle's example excludes item type `ShipItem`.

### transactionaccountingline [C][T]
`transaction`, `transactionline`, `accountingbook`, `account`, `debit`, `credit`, `amount`, `netamount`,
`amountpaid`, `amountunpaid`, `paymentamountunused`, `paymentamountused`, `posting`, `exchangerate`.
Oracle's example joins it with `transactionLine.id = TransactionAccountingLine.transactionline AND
transactionLine.transaction = TransactionAccountingLine.transaction`.
Multi-book accounts have several rows per line, one per `accountingbook`. Filter the book.

### customer [C]
`id`, `entityid`, `companyname`, `email`, `isinactive`, `isperson`, `firstname`, `lastname`, `salesrep`,
`terms`, `category`, `currency`, `externalid`, `parent`, `datecreated`, `lastmodifieddate`,
`entitystatus`, `creditlimit`, `balancesearch`, `overduebalancesearch`, `defaultbillingaddress`.
`[C]` shows no `subsidiary` on `customer`. In OneWorld the customer to subsidiary link is a separate
relationship table. Verify in the Records Catalog.

### vendor [C]
`id`, `entityid`, `companyname`, `email`, `isinactive`, `terms`, `category`, `currency`, `externalid`,
`datecreated`, `lastmodifieddate`, `balance`.

### employee [C][T][O]
`id`, `entityid`, `firstname`, `lastname`, `email`, `isinactive`, `giveaccess`, `supervisor`, `title`,
`department`, `location`, `subsidiary`, `hiredate`, `datecreated`, `lastmodifieddate`, `externalid`,
`employeetype`, `class`, `issalesrep` [O example], `expenselimit` [O example].

### item [C]
`id`, `itemid`, `displayname`, `itemtype`, `isinactive`, `description`, `salesdescription`,
`purchasedescription`, `cost`, `averagecost`, `lastpurchaseprice`, `incomeaccount`, `assetaccount`,
`externalid`, `createddate` (Date), `lastmodifieddate`, `parent`, `class`, `department`, `location`,
`upccode`, `reorderpoint`, `preferredstocklevel`, `totalquantityonhand`, `quantityonhand`,
`quantityavailable`, `isonline`, `subsidiary`, `vendor`.
`[C]` shows no `baseprice` or `cogsaccount` column. Pricing lives in a separate price table.

### inventoryitemlocations [C]
`item`, `location`, `quantityonhand`, `quantityavailable`, `quantitycommitted`, `quantityonorder`,
`quantitybackordered`, `quantityintransit`, `reorderpoint`, `preferredstocklevel`, `cost`, `averagecostmli`.
Needs the Multi-Location Inventory feature. A forum thread reports errors on `quantityonorder` and
`quantityavailable` in some multi-location setups, so test the columns you use.

### account [C]
`id`, `acctnumber`, `accountsearchdisplayname`, `fullname`, `displaynamewithhierarchy`, `accttype`,
`isinactive`, `parent`, `currency`, `subsidiary`, `description`, `externalid`, `issummary`, `eliminate`.
No balance column.

### accountingperiod [C]
`periodname`, `startdate`, `enddate`, `closed`, `isinactive`, `isposting`, `isquarter`, `isyear`,
`isadjust`, `parent`, `fiscalcalendar`, `alllocked`, `aplocked`, `arlocked`.

### Others [C]
- `subsidiary`: `id`, `name`, `fullname`, `parent`, `isinactive`, `iselimination`, `currency`, `country`.
- `location`: `id`, `name`, `fullname`, `parent`, `isinactive`, `subsidiary`, `usebins`, `lastmodifieddate`.
- `department`, `classification`: `id`, `name`, `fullname`, `parent`, `isinactive`, `externalid`.
- `contact`: `id`, `entityid`, `firstname`, `lastname`, `email`, `company`, `title`, `isinactive`.
- `role`: `id`, `name`, `scriptid`, `isinactive` [T]. `employeerolesforsearch`: `entity`, `role` [T][C].
  `rolepermissions`: `role`, `name`, `permlevel` [T].
- `scriptdeployment`: `id`, `scriptid`, `script`, `title`, `status`, `isdeployed`, `loglevel`,
  `recurrenceminutes`, `starttime`, `url`.
- `customrecordtype`: `scriptid`, `name`, `isinactive`, `owner`, `description`.
- `systemnote`: `date`, `field`, `name`, `newvalue`, `oldvalue`, `record`, `recordid`, `recordtypeid`,
  `role`, `context`.
- `file`: `id`, `name`, `filetype`, `filesize`, `folder`, `createddate`, `lastmodifieddate`, `isinactive`.
- `supportcase`: `id`, `casenumber`, `company`, `title`, `status`, `priority`, `assigned`, `datecreated`,
  `startdate`, `subsidiary`, `origin`.

## Join paths

| From | To | Condition | Source |
|---|---|---|---|
| transactionline | transaction | `transactionline.transaction = transaction.id` | [T][O] |
| transaction | entity / customer / vendor | `transaction.entity = <table>.id` | [T] |
| transaction | employee | `transaction.employee = employee.id` (LEFT JOIN, not every type has one) | [T] |
| transactionline | item | `transactionline.item = item.id` | [T] |
| transactionaccountingline | transaction | `.transaction = transaction.id` | [T] |
| transactionaccountingline | transactionline | `.transactionline = transactionline.id` and same `transaction` | [O] |
| transactionaccountingline | account | `.account = account.id` | [O] |
| customer | employee | `customer.salesrep = employee.id` | [O] |
| employee | employee (supervisor) | `employee.supervisor = supervisor.id` | [T] |
| employeerolesforsearch | employee, role | `.entity = employee.id`, `.role = role.id` | [T] |
| rolepermissions | role | `.role = role.id` | [T] |
| inventoryitemlocations | item, location | `.item = item.id`, `.location = location.id` | [C] |

## Display values
`BUILTIN.DF(column)` replaces a join for display text. Tim Dietrich's examples apply it to
`Transaction.Type`, `Transaction.Status`, `Transaction.Entity`, `Item.ItemType` and
`RolePermissions.PermLevel`. Un-aliased function results are named `EXPR1`, `EXPR2`, so alias them.
