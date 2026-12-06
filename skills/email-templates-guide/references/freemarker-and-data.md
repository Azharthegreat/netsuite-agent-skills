# FreeMarker and data available in email templates

Source tags: **Docs** = stated on an Oracle Help Center page listed in `sources.md`.
**Common** = widely seen NetSuite behaviour or standard FreeMarker, not confirmed on a page read
for this skill. **Verify** = confirm with a test merge in your account.

## Syntax NetSuite documents
| Need | Syntax | Source |
|---|---|---|
| Print a body field | `${customer.phone}` | Docs |
| Print the user signature | `${preferences.message_signature}` | Docs |
| Print the company logo | `<img src=${companyinformation.logoUrl}>` | Docs |
| Loop a sublist | `<#list customer.contactRoles as cr>${cr.contact}</#list>` | Docs |
| Safe indexed access | `<#if 1 < customer.contactRoles?size>...</#if>` | Docs |
| Check a value exists | `?has_content` | Docs |
| Condition | `<#if (customer.overdueBalance > 0)>overdue<#else>current</#if>` | Docs |
| FreeMarker inside HTML attributes | wrap in `<#--FM:BEGIN-->` ... `<#--FM:END-->` | Docs |
| Include a shared header | `<#include "123">` (file id) | Docs |
| Fallback value | `${customer.phone!"N/A"}` | Common (standard FreeMarker) |
| Format a number or date | `?string("0.00")`, `?string("MM/dd/yyyy")` | Common (standard FreeMarker) |

Field, sublist and record ids are the SuiteScript ids. Camel case and lower case both work.

## Records by email context (Docs)
| Context | Records available |
|---|---|
| Campaign and Sales Campaign email | `entity` (customer, contact, vendor, partner or employee); parent company when the recipient is a contact |
| Support Case Notification | `case`, `customer` |
| Customer Issue Notification | `issue`, `case` |
| Employee Issue Notification | `issue` |
| Online Form Notification | `customer`, form name only |
| Login Access Notification | `entity` |
| Web site order notifications | `web site`, `customer`, `sales order`; `item fulfilment` for Order Fulfilled |
| Web site digital delivery | `web site`, `customer`, `sales order`, `cash sale`, `gift certificate` (by notification) |

Oracle also lists "synthetic fields" that exist only in templates, not in SuiteScript: customer,
subsidiary, sales rep, user, case, web site, sales order, cash sale and item fulfillment sets.
Open the Synthetic Fields for Scriptable Templates topic for the names.

## Node types (Docs)
- **Scalar**: a field value; prints.
- **Hash**: a record or subrecord; reach scalars with dot notation; does not print.
- **Sequence**: a sublist; zero-based index in square brackets.

## Transaction email variables (Verify)
Oracle's transaction-email page names the template list and the form setting but, in the pages
read for this skill, does not list the variable names. In practice templates for a transaction
email usually reach the transaction as `transaction` and the customer as `entity`, with line items
under `transaction.item`. Treat these as Common and confirm by merging a test record. Web store
order notifications use `salesorder` (Docs sample: `<#list salesorder.item as itemline>`).

## Errors and what they usually mean
Oracle's pages do not catalogue error text. These follow from the syntax rules above.
| Symptom | Likely cause | Fix |
|---|---|---|
| Template will not save, error near an HTML attribute | FreeMarker directive inside a quoted attribute | Wrap with `FM:BEGIN` and `FM:END` |
| Merge fails with "null or missing" style error (standard FreeMarker wording) | Field is empty or the variable name is wrong for this context | `?has_content`, a default, or fix the name |
| Index error on a sublist | Row does not exist | Guard with `?size` |
| Raw `${...}` appears in the email | Template merged as plain text, or the file was saved as non-scriptable | Confirm the template is scriptable; re-merge |
| Fields blank for a script merge only | Merge was called without `entity`, `recipient` or `transactionId` | Pass the record context to `render.mergeEmail` |
| Included header missing | `include` used a template id, an external URL timed out (5 s), or the file nests another include | Use a file id; host files in the File Cabinet |
| Wrong record type in the Insert Field list | Template Record Type was restricted to another type | Change or clear Record Type |

## Language and formatting
- With Multi-Language on, system email templates have a subtab per language (Docs). Test each.
- UK Edition: the business address and VAT number must appear in the footer of emails sent
  outside the company (Docs).
- Templates saved from an external editor must be `.txt`, `.html` or `.htm` (Docs); SDF also
  accepts `.ftl`.
