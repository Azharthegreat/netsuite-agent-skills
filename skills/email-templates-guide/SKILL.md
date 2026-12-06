---
name: email-templates-guide
description: Build, test and debug NetSuite email templates (Documents > Templates > Email Templates) written in FreeMarker, and use them from SuiteScript (N/render mergeEmail), from the Send Email workflow action and as transaction email templates. Use when someone says "email template shows blank fields", "FreeMarker error in email template", "merge email in a script", "template not in the Send Email action list", "customer gets the default invoice email", "template category missing", or "which fields can I use in an email template".
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite email templates guide

An email template looks simple until it goes to a customer with a blank name, a raw `${...}` in the
subject, or the plain default invoice email because the form was never customized. Templates are
used from four places (the record's Email subtab, a workflow, a script, a transaction form) and
each has its own rule for which template is allowed and which data it can see.

## When to use
- Writing or fixing a scriptable (FreeMarker) email template.
- Calling a template from SuiteScript or the Send Email workflow action.
- Choosing a template for an invoice, sales order or other transaction email.
- A merged email renders blank fields, errors on save, or the wrong template is used.

For sending the merged message (author, recipients, limits, relatedRecords), use
`netsuite-email-from-script`. For PDF output, use `advanced-pdf-freemarker-templates`.

## Workflow
This skill reads and drafts. Creating or editing templates, customizing forms and sending test
email in production stop for the user's yes. Work in a sandbox first.

1. **Identify the use.** Record Email subtab, transaction form, Send Email workflow action,
   script, system email (Setup > Company > Company Management > System Email Templates), or
   marketing campaign. Campaign templates are a separate list (Documents > Templates >
   Marketing Templates); this skill does not cover them.
2. **Find or create the template** at Documents > Templates > Email Templates > New. Set Name,
   Record Type (restricts where it can be used; blank means all record types), Description,
   Subject (FreeMarker is allowed in the subject), and the body from a File or the Text Editor.
   Transaction emails need **Transaction** as the Record Type. Categories appear on a Categories
   subtab only when the CRM Template Categories feature is on.
3. **Pick the data context.** The variables available depend on the context (see
   `references/freemarker-and-data.md`). Use the same record, field and sublist ids as SuiteScript;
   look them up in the SuiteScript Records Browser. Confirm names with a test merge rather than
   guessing.
4. **Write defensively.** Test every optional value with `?has_content` or give it a default.
   Guard sublist indexes with `?size`. Wrap FreeMarker inside HTML attributes in
   `<#--FM:BEGIN-->` and `<#--FM:END-->`. Start from `templates/invoice-email.ftl`.
5. **Hook it up** for the use from step 1:
   - **Transaction form:** Customization > Forms > Transaction Forms, Customize the form, set
     **Email Message Template**, Save. Standard forms cannot take a custom template.
   - **Workflow:** Send Email action, Content, **Use Template**. Needs the Mail Merge feature.
   - **Script:** `render.mergeEmail` then `email.send` (see `references/script-and-workflow.md`).
6. **Test with real shapes of data.** One record with every field filled, one with optional
   fields empty, one with a long sublist, one in each language if Multi-Language is on. In a
   workflow, put your own address in the Cc fields of Sender and Recipient, run it, read the
   Workflow Execution Log, then restore the real addresses before releasing.
7. **Ship by SDF** when the template must travel: `emailtemplate` object, scriptid prefix
   `custemailtmpl`. Deploy stops for the user's yes (see `sdf-deploy-preflight`).

## Rules
- Templates here do not support email marketing campaigns. Campaigns use Email Marketing
  Templates.
- A custom template cannot be assigned to a standard transaction form. Customize the form first;
  until then the transaction email uses the NetSuite default template.
- Supported transaction types for form-level templates include Sales Order, Invoice, Cash Sale,
  Purchase Order, Estimate, Credit Memo, Return Authorization, Cash Refund, Opportunity, Purchase
  Contract, Blanket Purchase Order and Request for Quote. SuiteScript can choose templates for all
  of these except GL Impact.
- Assigning templates to transaction types needs the Email Templates and Custom Transaction
  Forms permissions. Editing system email templates needs Set Up Company.
- Attachments: do not embed files. Link to a File Cabinet file that has Available Without Login
  checked. The Send Email action caps each attached file at 10 MB.
- Deep links to records must use the account-specific domain tag, or NetSuite rejects links that
  lack the account id (Oracle: Including URLs in Email Templates).
- `<#include "123">` takes a File Cabinet file id, not a template id. An included file cannot
  include another. An external URL that does not answer in five seconds is skipped silently.
- A marketing template that sends over 10,000 emails a month needs a campaign email domain.
- Private templates (Restrict Access subtab) are invisible to other users, which looks like
  "my template is missing from the list" for the next person.
- Test in a sandbox with test recipients. A refreshed sandbox still holds real customer email
  addresses, so route email first (`netsuite-sandbox-refresh-checklist`).

## Output
- The template (subject and body) saved under `templates/` or pasted, with every variable used
  and the context it comes from.
- A test table: case, data, expected render, actual render, PASS, FAIL or Not verified.
- The hookup steps used (form, workflow action, script) and the exact setting names changed.
- Anything not verified in the user's account (variable names, language versions).

## Example
Request: "Our invoice email shows 'Dear ,' for some customers and still uses the default
template."

Answer shape: the form in use is a standard form, so the **Email Message Template** field is not
available; customize the form, then select the template. The greeting reads a field that is empty
when a customer is a company with no first name, so use
`<#if entity.firstName?has_content>${entity.firstName}<#else>Customer</#if>` (variable names to
be confirmed with a test merge). Test table has three rows: person, company, no email on the
transaction. Ask before saving the form in production.
