/**
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 *
 * Custom module (no @NScriptType): the same sales order created in standard mode and in dynamic mode.
 * Load with define(['./example_record_modes'], (modes) => { ... }).
 *
 * All ids are placeholders. Replace them with ids from your sandbox.
 * Saving a record in production needs the user's approval. Test in sandbox.
 */
define(['N/record', 'N/log'], (record, log) => {

    /**
     * Standard mode: set explicit values. Sourcing and validation run at save.
     * Lines use insertLine + setSublistValue with an explicit line index.
     * lines: [{ item: 123, quantity: 1 }]
     */
    const createOrderStandard = (customerId, lines) => {
        const rec = record.create({
            type: record.Type.SALES_ORDER,
            isDynamic: false,
            defaultValues: { entity: customerId }
        });

        lines.forEach((l, i) => {
            rec.insertLine({ sublistId: 'item', line: i });
            rec.setSublistValue({ sublistId: 'item', fieldId: 'item', line: i, value: l.item });
            rec.setSublistValue({ sublistId: 'item', fieldId: 'quantity', line: i, value: l.quantity });
        });

        // enableSourcing sources dependent fields for empty fields (standard mode only).
        return rec.save({ enableSourcing: true });
    };

    /**
     * Dynamic mode: values source as they are set, so order matters.
     * Set the driving field (entity) first. Every line must be committed.
     */
    const createOrderDynamic = (customerId, lines) => {
        const rec = record.create({
            type: record.Type.SALES_ORDER,
            isDynamic: true
        });

        rec.setValue({ fieldId: 'entity', value: customerId });
        // Set fields that entity can overwrite (terms and others) after this point.

        lines.forEach((l) => {
            rec.selectNewLine({ sublistId: 'item' });
            rec.setCurrentSublistValue({ sublistId: 'item', fieldId: 'item', value: l.item });
            rec.setCurrentSublistValue({ sublistId: 'item', fieldId: 'quantity', value: l.quantity });
            rec.commitLine({ sublistId: 'item' });
        });

        return rec.save(); // enableSourcing is ignored in dynamic mode
    };

    /** Edits an existing line quantity in either mode. */
    const setLineQuantity = (rec, lineIndex, quantity) => {
        if (rec.isDynamic) {
            rec.selectLine({ sublistId: 'item', line: lineIndex });
            rec.setCurrentSublistValue({ sublistId: 'item', fieldId: 'quantity', value: quantity });
            rec.commitLine({ sublistId: 'item' });
        } else {
            rec.setSublistValue({ sublistId: 'item', fieldId: 'quantity', line: lineIndex, value: quantity });
        }
    };

    const safeCreate = (fn, customerId, lines) => {
        try {
            return fn(customerId, lines);
        } catch (e) {
            log.error({ title: e.name, details: e.message + ' customer ' + customerId });
            throw e;
        }
    };

    return { createOrderStandard, createOrderDynamic, setLineQuantity, safeCreate };
});
