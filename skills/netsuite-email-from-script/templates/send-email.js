/**
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 *
 * Custom module (no @NScriptType): helpers for sending email from server scripts.
 * Load it from a User Event, scheduled or Map/Reduce script with
 *   define(['./example_email_helper'], (mail) => { ... })
 * Adjust the path to where you store the file.
 *
 * Script parameter to create on the calling script record:
 *   custscript_example_email_author   Type: List/Record   List/Record: Employee
 * The parameter value is the Employee internal id, which is what email.send needs.
 *
 * Sending email in production needs the user's approval. Test in sandbox to an address you own.
 */
define(['N/email', 'N/file', 'N/runtime', 'N/error', 'N/log'], (email, file, runtime, error, log) => {

    const AUTHOR_PARAM = 'custscript_example_email_author';
    const MAX_RECIPIENTS_PER_SEND = 10;            // recipients + cc + bcc, email.send
    const MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024; // per attachment
    const MAX_MESSAGE_BYTES = 15 * 1024 * 1024;    // whole message; encoding can add size, so keep headroom

    /** Reads the Employee id from the List/Record script parameter and refuses anything else. */
    const getAuthorId = () => {
        const raw = runtime.getCurrentScript().getParameter({ name: AUTHOR_PARAM });
        const id = Number(raw);
        if (!id || id <= 0) {
            throw error.create({
                name: 'MISSING_EMAIL_AUTHOR',
                message: 'Script parameter ' + AUTHOR_PARAM + ' must be set to an Employee (internal id).',
                notifyOff: true
            });
        }
        return id;
    };

    /** Loads files by internal id and checks the size limits before the send. Each load costs 10 units. */
    const loadAttachments = (fileIds) => {
        const files = [];
        let total = 0;
        (fileIds || []).forEach((id) => {
            const f = file.load({ id: id });
            if (f.size > MAX_ATTACHMENT_BYTES) {
                throw error.create({
                    name: 'ATTACHMENT_TOO_LARGE',
                    message: 'File ' + id + ' is ' + f.size + ' bytes. Limit is ' + MAX_ATTACHMENT_BYTES + ' per attachment.',
                    notifyOff: true
                });
            }
            total += f.size;
            files.push(f);
        });
        if (total > MAX_MESSAGE_BYTES) {
            throw error.create({
                name: 'MESSAGE_TOO_LARGE',
                message: 'Attachments total ' + total + ' bytes. Message limit is ' + MAX_MESSAGE_BYTES + ' including encoding.',
                notifyOff: true
            });
        }
        return files;
    };

    /**
     * Sends one message with email.send (20 units).
     * @param {Object} o
     * @param {Array<number|string>} o.recipients    internal ids and/or email addresses
     * @param {Array<number|string>} [o.cc]
     * @param {Array<number|string>} [o.bcc]
     * @param {string} o.subject
     * @param {string} o.body                       HTML or plain text
     * @param {number[]} [o.fileIds]                File Cabinet internal ids
     * @param {Object} [o.related]                  one of: { transactionId } | { activityId } | { customRecord: { id, recordType } }, plus optional entityId
     * @param {boolean} [o.internalOnly]
     * @param {string} [o.replyTo]
     */
    const sendOne = (o) => {
        const cc = o.cc || [];
        const bcc = o.bcc || [];
        const count = (o.recipients || []).length + cc.length + bcc.length;
        if (count === 0) {
            throw error.create({ name: 'NO_RECIPIENTS', message: 'No recipients supplied.', notifyOff: true });
        }
        if (count > MAX_RECIPIENTS_PER_SEND) {
            throw error.create({
                name: 'TOO_MANY_RECIPIENTS',
                message: count + ' recipients. email.send allows ' + MAX_RECIPIENTS_PER_SEND + '. Split the list or use sendBulk.',
                notifyOff: true
            });
        }

        const options = {
            author: getAuthorId(),
            recipients: o.recipients,
            subject: o.subject,
            body: o.body
        };
        if (cc.length) { options.cc = cc; }
        if (bcc.length) { options.bcc = bcc; }
        if (o.replyTo) { options.replyTo = o.replyTo; }
        if (o.internalOnly === true) { options.isInternalOnly = true; }
        if (o.related) { options.relatedRecords = o.related; }
        if (o.fileIds && o.fileIds.length) { options.attachments = loadAttachments(o.fileIds); }

        try {
            email.send(options); // returns void: the Message record id is not available
        } catch (e) {
            log.error('email.send failed', JSON.stringify({
                name: e.name,
                message: e.message,
                recipientCount: count,
                related: o.related || null
            }));
            throw e; // let the caller decide; in Map/Reduce this reaches summarize
        }
    };

    /**
     * Sends the same message to many addresses with email.sendBulk (10 units, no bounceback).
     * Oracle states no recipient maximum for sendBulk; test your volume.
     */
    const sendBulk = (o) => {
        try {
            email.sendBulk({
                author: getAuthorId(),
                recipients: o.recipients,
                subject: o.subject,
                body: o.body,
                replyTo: o.replyTo
            });
        } catch (e) {
            log.error('email.sendBulk failed', e.name + ': ' + e.message);
            throw e;
        }
    };

    return { getAuthorId, sendOne, sendBulk };
});
