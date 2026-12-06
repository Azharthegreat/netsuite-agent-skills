---
name: custom-transaction-types
description: Design, deploy and script NetSuite custom transaction types (Customization > Lists, Records, & Fields > Transaction Types): styles (Basic, Journal, Header only, Sales, Purchase), statuses, GL impact, numbering, permissions, the SDF customtransactiontype object, record type ids such as customtransaction_x in SuiteScript, and when to use a custom record instead. Use when someone says "custom transaction", "custom transaction type", "customtransaction_ script id", "need a new transaction that posts to GL", "can't change the transaction style", "custom status", "should this be a custom record or a custom transaction", or "customtransactiontype in SDF".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite custom transaction types

A custom record is a table. A custom transaction is a real transaction: it has a number, a
status, a posting period, lines, a GL impact, role permissions and appears in transaction
searches. That makes it the right tool for a business event with money in it, and a heavy one for
anything else. The first save also fixes some choices for good, so the style and the credit or
debit direction are worth a minute of design.

## When to use
- A process needs its own transaction with amounts, lines and optionally GL posting (accruals,
  depreciation entries, internal charges, group purchases).
- Someone asks whether to use a custom transaction type or a custom record.
- A custom transaction type must be deployed with SDF or scripted.
- A change to a custom transaction type fails because instances exist.

## Workflow
Creating or editing a type, and deploying it, write to the account. They stop for the user's yes,
go through a sandbox first, and a deploy follows `sdf-deploy-preflight`.

1. **Decide: transaction or custom record.** Use the decision table in
   `references/transaction-vs-record.md`. If there is no GL impact, no amounts and no need for
   transaction-style numbering, permissions, statuses and workflows, use a custom record
   (`custom-record-designer`).
2. **Choose the style.** Oracle's styles are Basic, Journal, Header only, Sales and Purchase.
   The style cannot be changed after the first save. There is no separate "query" style in Oracle's
   documentation; if a requirement says "query style", ask what it means (usually a read-only
   listing, which is a saved search or a custom record, not a transaction type).

   | Style | Lines | GL impact | Use for |
   |---|---|---|---|
   | Basic | One `amount` per line to a chosen account (no debit or credit columns); one balancing account set on the type | Posts; the Credit box decides which side the lines and the balancing account take | Expense-report-like entries |
   | Journal | `debit` and `credit` per line to accounts chosen at entry; at least two lines; must balance | Posts; only style allowed to post to elimination subsidiaries | Journal-like entries |
   | Header only | No Lines sublist | Calculated by a Custom GL Lines plug-in | Impact derived from header data |
   | Sales | Item sublist, inventory impact, SuiteTax taxes, revenue recognition | Invoice-like | Sales documents |
   | Purchase | Item and Expenses sublists, amortization, SuiteTax taxes | Vendor-bill-like | Purchase documents |

3. **Check the account.** The Custom Transactions feature must be on: Setup > Company > Enable
   Features, SuiteCloud subtab (in multi-subsidiary accounts it can appear in the SuiteGL
   section). It needs an administrator; SDF cannot enable it. Creating types needs the Custom
   Transaction Types permission (Setup subtab of the role, Create level or higher to create types); by default only administrators
   have it.
4. **Define the type.** Customization > Lists, Records, & Fields > Transaction Types > New.
   Name (singular noun, unique), ID, Transaction Style, Allow Void Transactions Using Reversing
   Journals, Class, Department and Location placement, Accounting subtab (Account, Credit box,
   Filter Account Type, Posting for Basic, Sales, Purchase), Statuses subtab, Document Numbers and
   Transaction Numbers subtabs, Permissions subtab. Use `references/design-decisions.md`.
5. **Decide the posting rule before the first instance.** The Credit box cannot change once
   instances exist. Statuses can be freely edited only before the first instance.
6. **Permissions.** Instance access is granted per role on the type (View, Create, Edit,
   Full), configured on the type or on the role. Saving a new type gives the creator's role Full.
7. **Package with SDF if it must travel.** `customtransactiontype` object; see
   `templates/customtransactiontype.xml` and the limits in Rules. Forms, instances and the Account
   field are not part of the XML.
8. **Script against it** using `templates/custom-transaction-script.js` and the id rules below.
9. **Test in a sandbox:** create an instance, check the GL impact, each status, void through a
   reversal, a role with View only, the numbering, a saved search and the print template. Record
   PASS, FAIL or Not verified.
10. **Ask before production.** State what is permanent: style, ID prefix, Credit box once
    instances exist, statuses once used.

## Rules
- **Record type id in SuiteScript** is the script id: `customtransaction_<id>` for Basic,
  Journal and Header only; `customsale_<id>` for Sales; `custompurchase_<id>` for Purchase. For a
  type with ID `_noie`, use `customtransaction_noie`. Find the ID on the Transaction Types list.
  Do not hard-code the numeric internal id: it differs between accounts.
- Instances are fully scriptable (create, update, copy, delete, search); all three user event
  entry points (beforeLoad, beforeSubmit, afterSubmit) work, and client scripts run. Scripts must
  use the SuiteScript APIs and not touch the DOM.
- The status field on the record is `transtatus`. Status codes are A to Z, assigned by NetSuite
  and unchangeable; see the Code column on the Statuses subtab. In SDF, a status is referenced as
  `<type scriptid>.<status scriptid>`, for example `customtransaction_example.open_status`.
- Status rules: before any instance, everything except ID can change and statuses can be deleted;
  after the first instance only the name and translations can change and no status can be
  deleted. New statuses can always be added. Custom statuses exist only on custom transaction
  types.
- Direct voids are never allowed. Voiding is by reversing journal, and only if the type allows it
  and the global preference Void Transactions Using Reversing Journals is on. Sales and Purchase
  types can void only transactions without inventory items.
- Numbering: Transaction Numbers is the autogenerated internal sequence; Document Numbers covers
  external numbers (a vendor's bill number, a check number) and does not apply to Purchase style.
  The Transaction Numbers subtab is hidden until Setup > Company > General Preferences, Show
  Transaction Numbering Setup, is checked.
- You cannot delete a type while instances or dependent records exist. A type from a bundle can
  be locked to editing.
- Renaming a type drops the old name, including on existing instances.
- Class, Department and Location changes apply to existing and new instances. Account, Filter
  Account Type and Posting changes apply to new or edited instances only; editing an old instance
  can change its GL impact.
- Web services: SOAP supports instances but not types (types are created in the UI and
  SuiteBundler). REST supports Basic, Journal and Header only types.
- Processed lines count toward the Monthly Transaction Lines metric of your service tier.
- Saved searches use the Transaction search type, where custom types appear in the Types list.
  The exact `type` filter value for N/search: verify in your account.
- Taxes on Sales and Purchase styles need SuiteTax.
- Configuration changes are audited in System Notes v2.

## Output
- Decision: transaction type or custom record, with the reasons.
- The type design table: name, ID and resulting script id, style, Credit box, Account, statuses
  (code, description, posting), numbering, class, department, location, permissions.
- The SDF object and the manual steps SDF cannot do (Account field, forms, numbering fields).
- Script snippets with the correct record type id, and the test table.
- A list of what is permanent and what is not verified.

## Example
Request: "We need a monthly accrual entry that debits expense accounts and credits one accrued
liability account. Finance wants an Open and an Approved status, and only Finance can create it."

Answer shape: a Basic type fits: lines to chosen expense accounts, one balancing account on the
type, so Account is the accrued liability account and the Credit box is checked: Oracle says a
checked Credit box credits the offset account and debits the line accounts (cleared reverses it).
The Credit box cannot change after the first instance, so confirm direction now. Lines carry
`account` and `amount`; Basic ignores `debit` and `credit`. Statuses: A Open (nonposting),
B Approved (posting) because types default to nonposting and posting is a per-status setting. ID
`_accrual` gives `customtransaction_accrual` in scripts. Permissions: Full for Finance, none for
others. The Account field is not in the SDF XML, so set it in the UI after deploy. Ask: "Create it
in the sandbox first?"
