# Using templates from scripts, workflows and forms

## From SuiteScript: N/render mergeEmail then N/email send
`render.mergeEmail(options)` (since 2015.2, server scripts, no governance cost) merges an existing
scriptable template and returns a `render.EmailMergeResult` with read-only `subject` and `body`
strings. It does not send. Load `N/email` to send.

| Option | Type | Required | Note |
|---|---|---|---|
| `templateId` | number | yes | Internal id of the template |
| `entity` | `{type, id}` | no | The entity |
| `recipient` | `{type, id}` | no* | *Can also be set in `email.send` |
| `customRecord` | `{type, id}` | no | Custom record context |
| `supportCaseId` | number | no | Case context |
| `transactionId` | number | no | Transaction context |

Oracle gives one line per option and does not describe how each changes the output. Pass every
context the template reads, then confirm with a test (Verify).

```javascript
/**
 * @NApiVersion 2.1
 * @NScriptType UserEventScript
 */
define(['N/render', 'N/email', 'N/runtime'], (render, email, runtime) => {
    const afterSubmit = (ctx) => {
        // Author must be an employee internal id from a script parameter (see netsuite-email-from-script)
        const authorId = Number(runtime.getCurrentScript().getParameter({ name: 'custscript_example_author' }));
        const rec = ctx.newRecord;
        const merged = render.mergeEmail({
            templateId: 123,                                   // placeholder
            entity: { type: 'customer', id: rec.getValue('entity') },
            recipient: { type: 'customer', id: rec.getValue('entity') },
            transactionId: Number(rec.id)
        });
        email.send({
            author: authorId,
            recipients: Number(rec.getValue('entity')),
            subject: merged.subject,
            body: merged.body,
            relatedRecords: { transactionId: Number(rec.id) }
        });
    };
    return { afterSubmit };
});
```

`email.send` facts (Docs): `subject` and `body` required; up to 10 recipients in total across
recipients, cc and bcc; message including attachments up to 15 MB, each attachment up to 10 MB;
20 governance units; `relatedRecords` accepts `transactionId`, `activityId`, `customRecord` or
`entityId` and a custom record, a transaction and an activity cannot be combined (only `entityId`
can sit beside them); sending as another user needs the Vicarious Email permission.

Template ids differ between sandbox and production. Read the id from a script parameter (a List/
Record parameter of type Email Template where available, verify in your account), not a literal.

## From a workflow: Send Email action
Content section, **Use Template** (requires the Mail Merge feature). Or **Custom** with Subject
and Body typed in. Fields: Sender (Specific Sender, From Field), Recipient (Send To Current
Record, Specific Recipient, Free Form Address, From Field), Cc and Bcc (comma separated, no
spaces, 1000 characters each), Attachment (File, From Field, Include Transaction, Include
Statement for customer-based workflows), **Include View Record Link**. Triggers: any trigger that
supports the action, or Scheduled.

Test steps (Oracle): add your own address to Cc in both Sender and Recipient, run the workflow,
read the Workflow Execution Log, check your inbox, restore the real addresses, then Release.

## From a transaction form
Customization > Forms > Transaction Forms, Customize the form, **Email Message Template**, Save.
Alternatively, from an open transaction: Customize > Customize Form. The default transaction email
template is chosen at Setup > Company > Email > Email Preferences (Administrator). Standard forms
cannot be assigned a custom template.

## Send in bulk
Transaction email in bulk runs as a mass update: Criteria subtab filters the transactions,
Recipients subtab sets which email field to try first (Transaction Email, Customer Email, Contact
Email), Message subtab takes a scriptable template, Preview then **Perform Update**. Templates are
limited to 4 MB.

## SDF
`emailtemplate` object, scriptid prefix `custemailtmpl`, XML file name equals the scriptid. Key
fields: `name`, `recordtype`, `subject`, `usesmedia`, `mediaitem`. With `usesmedia` F the body file
sits beside the XML as `<scriptid>.template.html`. With T, `mediaitem` points to a File Cabinet
path (`.html`, `.ftl` or `.txt`). Only account customization projects can reference files already
in the target account.
