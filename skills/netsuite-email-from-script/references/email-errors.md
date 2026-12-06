# N/email errors and limits

From Oracle's `email.send(options)` and `email.sendBulk(options)` topics.

## Errors

| Error code | Message (Oracle) | Cause | Fix |
|---|---|---|---|
| `SSS_AUTHOR_MUST_BE_EMPLOYEE` | The author internal id or email must match an employee. | `author` is not an Employee id or email | Use an Employee internal id. Make the script parameter List/Record pointing at Employee |
| `SSS_INVALID_TO_EMAIL` | One or more recipient emails are not valid. | A `recipients` address is malformed | Validate addresses before the call |
| `SSS_INVALID_CC_EMAIL` | One or more cc emails are not valid. | A `cc` address is malformed | Same |
| `SSS_INVALID_BCC_EMAIL` | One or more bcc emails are not valid. | A `bcc` address is malformed | Same |
| `SSS_MAXIMUM_NUMBER_RECIPIENTS_EXCEEDED` | You may have a maximum number of 10 recipients. | `recipients` + `cc` + `bcc` is more than 10 (`send`) | Split into several sends, or use `sendBulk` |
| `SSS_MISSING_REQD_ARGUMENT` | {method}: Missing a required argument: {param} | `author`, `recipients`, `subject` or `body` missing or undefined | Check the variable is defined and not an empty parameter |
| `WRONG_PARAMETER_TYPE` | Wrong parameter type: {param} is expected as {type}. | A value has the wrong type, for example `author` as a string name | Convert with `Number()`, pass arrays where arrays are expected |
| `SSS_FILE_CONTENT_SIZE_EXCEEDED` | The file content you are attempting to access exceeds the maximum allowed size of 10MB. | One attachment is over 10 MB | Shrink or split the file, or send a link |
| `ATTACH_SIZE_EXCEEDED` | This message exceeds the limit of 15 MB. | Message plus attachments over 15 MB | Remove attachments. Encoding makes attachments larger than their file size |
| Permission Violation | (Oracle describes it without a code) | Sending as another user without the Vicarious Email permission | Add the permission to the executing role, or send as the running user |

`sendBulk` lists the same errors except the recipient maximum.

## Reading an error in a script

```javascript
try {
    email.send(options);
} catch (e) {
    // e.name holds the code, for example SSS_AUTHOR_MUST_BE_EMPLOYEE
    log.error(e.name, e.message);
}
```

In a Map/Reduce summarize stage the error is a serialized string. `JSON.parse` it and read `name` and `message`.

## Limits

| Item | `email.send` | `email.sendBulk` |
|---|---|---|
| Governance | 20 units | 10 units |
| Recipients | 10 in total (recipients + cc + bcc) | no maximum stated |
| Total message size | 15 MB including attachments | 15 MB including attachments |
| Single attachment | 10 MB | 10 MB |
| Attachments | server scripts only | server scripts only |
| Bounceback notifications | yes | no |
| Mail server | transactional | bulk |
| Supported in | client and server | client and server |
| Promise variants | client only | client only |

## Units per script type

| Script type | Units | Sends at most (nothing else in the script) |
|---|---|---|
| User Event | 1,000 | 50 with `send`, 100 with `sendBulk` |
| Map or reduce invocation | 1,000 / 5,000 | 50 / 250 with `send` |
| Scheduled | 10,000 | 500 with `send` |
| Workflow Action | 1,000 per state | 50 with `send` |
| Client | 1,000 | 50 with `send` |

Real scripts also spend units on loads, saves and searches. Leave a reserve.

## Related

- Sending from a User Event: send from `afterSubmit`, never `beforeSubmit`.
- Sending in bulk to customers with campaign content: use the campaign tools, not `N/email`.
- Oracle's N/email script sample passes `recipients: recipientId` and uses `recordId` and `recordTypeId` that are never defined. It is a fragment, not a working script.
