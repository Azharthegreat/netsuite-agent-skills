# Custom GL Lines interface

## Entry point

| Version | Signature | Notes |
|---|---|---|
| SuiteScript 2.x | `customizeGlImpact(context)` | Not compatible with 1.0. Oracle's sample: `@NApiVersion 2.x`, `@NScriptType customglplugin`, `define(function() { ... return { customizeGlImpact: customizeGlImpact }; })` |
| SuiteScript 1.0 | `customizeGlImpact(transactionRecord, standardLines, customLines, book)` | Oracle: you cannot change this signature. Oracle's "Adding the Plug-in Implementation" page links the 1.0 file-creation topic |

The development workflow page still tells you to write the script with 1.0, while the overview says 2.x is also supported. Treat 2.x as supported and verify in your account.

## context (2.x), all read-only

| Property | Type | Use |
|---|---|---|
| `standardLines` | StandardLines | Read the standard GL impact lines |
| `customLines` | CustomLines | Create custom lines |
| `transactionRecord` | ReadOnlyTransactionRecord | Read field values with `getValue`. Cannot be modified. In synchronous mode the record id is not available on a new transaction |
| `book` | AccountingBook | The current book. `book.id` is used in Oracle's sample. Methods exist to test primary or secondary |

## StandardLines
- `count` (number, read-only): number of standard lines with GL impact for the current book. Counts visible and hidden lines.
- `getLine({ index })`: returns a StandardLine, index from 0. Line 0 is the summary line.
- StandardLine (2.x) properties, all read-only per Oracle's StandardLine page: `accountId`, `amount`, `classId`, `creditAmount`, `debitAmount`, `departmentId`, `entityId`, `id`, `isPosting`, `isTaxable`, `locationId`, `memo`, `subsidiaryId`, `taxAmount`, `taxableAmount`, `taxItemId`, `taxType`, plus `getSegmentValueId({ segmentId })`. Oracle's 2.x sample reads `context.standardLines.getLine({index: 0}).accountId`. In 1.0 the same values come from getters such as `getAccountId()`, `getDebitAmount()` and `getCreditAmount()`.

## CustomLines
- `count` (number, read-only): custom lines for the current book.
- `addNewLine()`: returns a new CustomLine.
- `getLine({ index })`: returns a CustomLine from index 0 (the options structure is not documented on the page used).

## CustomLine
| Member | Type | Notes |
|---|---|---|
| `accountId` | number | GL account internal id. Required |
| `debitAmount` | string | Rounded to currency precision |
| `creditAmount` | string | Must be positive |
| `amount` | string, read-only | A credit carries a negative sign |
| `memo` | string | |
| `entityId` | number | Customers, jobs, leads, prospects, vendors, employees, other names. Vendors not on A/P lines, customers not on A/R lines. Entity must share the transaction subsidiary and currency and be active. Book-specific lines cannot use an A/P or A/R account with an entity |
| `departmentId`, `classId`, `locationId` | number | Internal ids |
| `isBookSpecific` | boolean | true: line stays in the primary book. false: copied to secondary books. Unset: primary only |
| `segments` | string[], read-only | Custom segment ids that can be set |
| `getSegmentValueId({ segmentId })`, `setSegmentValueId({ segmentId, segmentValueId })` | | Omit the value to unset |

## Process flow
1. A matching transaction is saved. Type, entity and subsidiary must match the configuration.
2. NetSuite builds the standard lines for the primary book.
3. `customizeGlImpact` runs with the primary book, creating custom lines.
4. With Multi-Book Accounting, standard lines are mapped to secondary books by your mapping rules, with custom lines that have `isBookSpecific` false. The function runs again for each secondary book.
5. Save completes. If the plug-in is asynchronous and pending, GL Impact shows a message.

The current version of the plug-in is always used. Oracle's process flow page does not describe edit and delete behaviour or the order of several implementations on one transaction: test both.

## Guidelines and validation
See SKILL.md Rules. In 1.0 terms, the guidelines tell you to check the transaction type, whether Multi-Book is on and whether the book is primary, and the department, class and location preferences.

## Seeing the results
- GL Impact page: the Custom Script column links the creating implementation.
- Transaction searches: the Custom GL filter finds transactions with or without custom lines. Report Builder can use Custom GL as a column or filter. Custom lines stay searchable after the implementation is deleted.
- The Custom GL Lines audit log needs administrator or Custom GL Lines Plug-in Audit Log permission.
