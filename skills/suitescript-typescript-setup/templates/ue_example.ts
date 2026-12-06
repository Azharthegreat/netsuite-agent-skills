/**
 * @NApiVersion 2.1
 * @NScriptType UserEventScript
 */

import type { EntryPoints } from 'N/types';
import * as log from 'N/log';
import * as record from 'N/record';

// Named export. NetSuite looks for entry points by name on the module,
// so do not write "export default { beforeSubmit }".
export const beforeSubmit: EntryPoints.UserEvent.beforeSubmit = (
    context: EntryPoints.UserEvent.beforeSubmitContext
) => {
    if (context.type !== context.UserEventType.CREATE) {
        return;
    }
    const memo = context.newRecord.getValue({ fieldId: 'memo' });
    log.audit({ title: 'beforeSubmit', details: `memo is: ${memo}` });
};

// Typing a record helper: the Type enum value is a string, e.g. 'salesorder'.
export const loadOrder = (id: number): record.Record =>
    record.load({ type: record.Type.SALES_ORDER, id });
