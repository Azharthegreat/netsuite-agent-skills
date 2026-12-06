---
name: netsuite-email-from-script
description: Writes and reviews SuiteScript 2.1 code that sends email with N/email. Covers the author rule (an Employee internal id from a List/Record script parameter), recipients, relatedRecords so the message shows on the record, attachments with N/file, size and recipient limits, governance cost, send versus sendBulk, and how to read the common errors such as SSS_AUTHOR_MUST_BE_EMPLOYEE. Use when email.send throws, the email does not appear on the record, an attachment is rejected, or a script must notify users.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# NetSuite Email From Script

Scripted email fails in dull ways. The author is a free-text script parameter that holds a name, not an employee id. The recipient list passes the 10-recipient cap. The email sends but never shows on the customer record because `relatedRecords` was left out. An attachment pushes the message over 15 MB. This skill sets the call up so none of that happens and reads the error when it does.

## When to use
- `email.send` or `email.sendBulk` throws, or a User Event, Map/Reduce or scheduled script needs to send a notification.
- The email arrives but is missing from the record's Communication subtab.
- An attachment is rejected, or a bulk send needs a cheaper call.
- A script parameter for the sender or recipients needs defining.

## Workflow
1. **Settle who sends.** `author` is required and is the internal id of an Employee (Oracle: find it under Lists > Employees). It is not an email address and not a name. Define the script parameter with Type List/Record and the list/record set to Employee, so the value is an internal id. Read it as a number.
2. **Check the permission.** If the author is not the user running the script, the executing role needs the Vicarious Email permission, otherwise a Permission Violation error is returned. For scheduled and Map/Reduce scripts the role is the deployment's Execute As Role.
3. **Settle who receives.** `recipients` takes a number, a string, or an array of either. Internal ids and email addresses can be mixed. With `send`, `recipients` plus `cc` plus `bcc` may not exceed 10 addresses in total.
4. **Attach to the record.** Pass `relatedRecords` so the Message record links to the right record (see Rules for the combinations). `email.send` returns nothing, so you cannot read the Message id from the call.
5. **Attachments.** Server scripts only. Pass an array of `file.File` objects, for example `file.load({ id })` (10 units each). Each file must be 10 MB or less and the whole message 15 MB or less. Encoding can make attachments larger than their file size, so leave headroom.
6. **Pick the call.** `email.send` (20 units, transactional server, bounceback notifications) or `email.sendBulk` (10 units, bulk server, no bounceback, Oracle recommends `send` for deliverability). Use the campaign API for marketing campaigns, not these.
7. **Budget the units.** Multiply calls by 20 (or 10) and add the rest of your script. A User Event has 1,000 units, so about 50 sends at most. Large lists belong in Map/Reduce (see `suitescript-mapreduce-builder`).
8. **Wrap and report.** Catch around the call, log `e.name` and `e.message` with the record id and recipient count, and decide whether one failed email should stop the job. In Map/Reduce, rethrow so the error reaches summarize.
9. **Test safely.** Test in sandbox to an address you own. Do not send to real customers from a test. Ask the user before running any script that sends email in production.

Use `templates/send-email.js` as the starting point.

## Rules
- `author` must resolve to an Employee. `SSS_AUTHOR_MUST_BE_EMPLOYEE` means it did not.
- Oracle's own samples use `author: -5` and `-515` without explaining either. Treat them as placeholders. Do not hard-code a negative author id. Use a parameter. If you inherit `-5` in old code, test what it does in your account before changing it.
- `send` and `sendBulk`: `subject`, `body`, `author` and `recipients` are required. Optional: `cc`, `bcc`, `replyTo`, `attachments`, `relatedRecords`, `isInternalOnly`.
- `body`: HTML tags make it an HTML email, otherwise plain text. To show XML as text, wrap it in `<pre>`.
- `replyTo`: a single external address, or a generic address created by the Email Capture plug-in.
- `isInternalOnly: true` hides the Message record from external entities such as customers. Default false.
- Only the first recipient appears in the Communication subtab Recipient column. Open the Message record (View) to see all.
- `relatedRecords` keys: `entityId` (any entity), `transactionId` (transaction or opportunity), `activityId` (case or campaign), `customRecord` with both `id` and `recordType`, where `recordType` is the integer id of the custom record type. For `send`, Oracle says custom record, transaction and activity are mutually exclusive and only `entityId` combines with another. The `sendBulk` page says parameters can be combined. Follow the stricter rule.
- `attachments` is supported in server scripts only. A client script cannot attach files.
- Client scripts can call `send.promise` and `sendBulk.promise`; server scripts use the synchronous calls.
- Recipients that exist as several record types get the message saved on each type, because ids are shared across types.
- No maximum recipient count is stated for `sendBulk` in Oracle's page. Do not assume unlimited. Test your volume.
- Do not put email addresses or sender ids in code. Use script parameters or a custom record.
- Do not email inside a loop in `beforeSubmit`. If the save fails the email has already gone. Send from `afterSubmit`.

## Output
1. The sending function or script, using the template, with parameters named.
2. The parameter definitions: id, type, List/Record target, example value type.
3. A units estimate for the expected volume and a note on which script type fits.
4. A test plan with a safe recipient and the Execution Log lines to check.
5. A line for anything not verified.

## Example
Request: "The nightly job emails the account manager when an invoice is overdue. It throws SSS_AUTHOR_MUST_BE_EMPLOYEE."

Answer shape: the author was a free-text parameter holding a name. Change the parameter to List/Record with Employee, read it with `Number(getParameter(...))`, and validate it is greater than zero before calling `email.send`. Add `relatedRecords: { transactionId: invoiceId, entityId: customerId }` only if your account accepts that combination for `send` (Oracle's `send` page allows `entityId` alongside one other record), and send from a Map/Reduce if there are more than about 40 overdue invoices per run (20 units each). Test in sandbox to your own address first.
