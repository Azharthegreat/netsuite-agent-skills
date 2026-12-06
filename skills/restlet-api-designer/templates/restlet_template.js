/**
 * Example RESTlet: JSON envelope, validation, error mapping, idempotent create.
 * Replace customrecord_example_item and its fields with your own record.
 * Create customrecord_example_idempotency (see references/idempotency-record.md) before
 * you deploy, or remove the idempotency block.
 *
 * @NApiVersion 2.1
 * @NScriptType Restlet
 * @NModuleScope SameAccount
 */
define(['N/record', 'N/search', 'N/runtime', 'N/log', 'N/crypto/random'],
    (record, search, runtime, log, random) => {

        const ITEM_TYPE = 'customrecord_example_item';
        const IDEM_TYPE = 'customrecord_example_idempotency';
        const MIN_UNITS_BEFORE_WRITE = 100;   // stop early instead of being killed at 0
        const MAX_PAGE = 100;

        // Field specs. Unknown fields are rejected, which catches typos in client code.
        const ITEM_SPEC = {
            name: { type: 'string', required: true, max: 100, field: 'name' },
            quantity: { type: 'integer', min: 0, max: 100000, field: 'custrecord_example_qty' }
        };

        // ---------- envelope ----------
        class ApiError extends Error {
            constructor(status, code, message, details) {
                super(message);
                this.status = status;
                this.code = code;
                this.details = details;
            }
        }

        const ok = (status, data, requestId, extra) => ({
            ok: true,
            status,
            data,
            meta: Object.assign({ requestId, remainingUsage: runtime.getCurrentScript().getRemainingUsage() }, extra || {})
        });

        const fail = (err, requestId) => ({
            ok: false,
            status: err.status,
            error: { code: err.code, message: err.message, details: err.details || null },
            meta: { requestId, remainingUsage: runtime.getCurrentScript().getRemainingUsage() }
        });

        // Map NetSuite error names to body status codes. Extend from your own logs.
        const NS_ERROR_MAP = {
            RCRD_DSNT_EXIST: [404, 'NOT_FOUND'],
            INSUFFICIENT_PERMISSION: [403, 'FORBIDDEN'],
            INVALID_FLD_VALUE: [422, 'INVALID_FIELD_VALUE'],
            SSS_REQUEST_LIMIT_EXCEEDED: [429, 'RATE_LIMITED']
        };

        const toApiError = (e) => {
            if (e instanceof ApiError) return e;
            const mapped = NS_ERROR_MAP[e && e.name];
            if (mapped) return new ApiError(mapped[0], mapped[1], String(e.message || mapped[1]));
            // Unknown: do not leak internals to the caller. The log carries the detail.
            return new ApiError(500, 'INTERNAL_ERROR', 'Unexpected error. Quote the requestId when reporting it.');
        };

        const handle = (verb, fn) => (input) => {
            const requestId = random.generateUUID();
            try {
                return fn(input, requestId);
            } catch (e) {
                const apiErr = toApiError(e);
                log.error({
                    title: verb + ' failed ' + requestId,
                    details: JSON.stringify({ name: e && e.name, message: e && e.message, stack: e && e.stack })
                });
                return fail(apiErr, requestId);
            }
        };

        // ---------- validation ----------
        const validate = (body, spec, { partial } = { partial: false }) => {
            const problems = [];
            if (body === null || typeof body !== 'object' || Array.isArray(body)) {
                throw new ApiError(400, 'BAD_REQUEST', 'Body must be a JSON object. Send Content-Type: application/json.');
            }
            Object.keys(body).forEach((k) => {
                if (!spec[k] && k !== 'idempotencyKey' && k !== 'id') problems.push({ field: k, issue: 'unknown field' });
            });
            Object.keys(spec).forEach((k) => {
                const rule = spec[k];
                const v = body[k];
                if (v === undefined || v === null) {
                    if (rule.required && !partial) problems.push({ field: k, issue: 'required' });
                    return;
                }
                if (rule.type === 'string') {
                    if (typeof v !== 'string') problems.push({ field: k, issue: 'must be a string' });
                    else if (rule.max && v.length > rule.max) problems.push({ field: k, issue: 'longer than ' + rule.max });
                    else if (rule.required && v.trim() === '') problems.push({ field: k, issue: 'must not be empty' });
                } else if (rule.type === 'integer') {
                    if (!Number.isInteger(v)) problems.push({ field: k, issue: 'must be an integer' });
                    else if (rule.min !== undefined && v < rule.min) problems.push({ field: k, issue: 'below ' + rule.min });
                    else if (rule.max !== undefined && v > rule.max) problems.push({ field: k, issue: 'above ' + rule.max });
                }
            });
            if (problems.length) throw new ApiError(422, 'VALIDATION_ERROR', 'Request failed validation.', problems);
        };

        const requireId = (value) => {
            const n = Number(value);
            if (!Number.isInteger(n) || n <= 0) throw new ApiError(400, 'BAD_REQUEST', 'id must be a positive integer.');
            return String(n);
        };

        const requireBudget = () => {
            if (runtime.getCurrentScript().getRemainingUsage() < MIN_UNITS_BEFORE_WRITE) {
                throw new ApiError(503, 'BUDGET_LOW', 'Not enough governance left to finish safely. Retry later.');
            }
        };

        // ---------- idempotency ----------
        const idemKey = (verb, key) => {
            if (typeof key !== 'string' || !/^[A-Za-z0-9_-]{8,100}$/.test(key)) {
                throw new ApiError(400, 'BAD_IDEMPOTENCY_KEY', 'idempotencyKey must be 8 to 100 characters: letters, digits, _ and -.');
            }
            return verb + ':' + key;
        };

        const findIdem = (fullKey) => {
            const rows = search.create({
                type: IDEM_TYPE,
                filters: [['custrecord_example_idem_key', 'is', fullKey]],
                columns: ['custrecord_example_idem_response']
            }).run().getRange({ start: 0, end: 1 });
            return rows.length ? JSON.parse(rows[0].getValue('custrecord_example_idem_response')) : null;
        };

        const saveIdem = (fullKey, responseBody) => {
            const rec = record.create({ type: IDEM_TYPE });
            rec.setValue({ fieldId: 'custrecord_example_idem_key', value: fullKey });
            rec.setValue({ fieldId: 'custrecord_example_idem_response', value: JSON.stringify(responseBody) });
            rec.save();
        };

        // ---------- helpers ----------
        const valuesFromBody = (body) => {
            const values = {};
            Object.keys(ITEM_SPEC).forEach((k) => {
                if (body[k] !== undefined) values[ITEM_SPEC[k].field] = body[k];
            });
            return values;
        };

        const readItem = (id) => {
            const r = search.lookupFields({
                type: ITEM_TYPE,
                id,
                columns: ['name', 'custrecord_example_qty']
            });
            return { id: Number(id), name: r.name, quantity: Number(r.custrecord_example_qty || 0) };
        };

        // ---------- verbs ----------
        const get = handle('GET', (params, requestId) => {
            if (params && params.id) {
                return ok(200, readItem(requireId(params.id)), requestId);
            }
            const limit = Math.min(Number(params.limit) || 25, MAX_PAGE);
            const offset = Math.max(Number(params.offset) || 0, 0);
            const rows = search.create({
                type: ITEM_TYPE,
                filters: [['isinactive', 'is', 'F']],
                columns: [search.createColumn({ name: 'internalid', sort: search.Sort.ASC }), 'name', 'custrecord_example_qty']
            }).run().getRange({ start: offset, end: offset + limit + 1 });
            const items = rows.slice(0, limit).map((r) => ({
                id: Number(r.id),
                name: r.getValue('name'),
                quantity: Number(r.getValue('custrecord_example_qty') || 0)
            }));
            return ok(200, items, requestId, { page: { limit, offset, hasMore: rows.length > limit } });
        });

        const post = handle('POST', (body, requestId) => {
            validate(body, ITEM_SPEC);
            const fullKey = idemKey('POST', body.idempotencyKey);
            const previous = findIdem(fullKey);
            if (previous) {
                // Same key, same answer. Replays do not create a second record.
                previous.meta = Object.assign({}, previous.meta, { replayed: true, requestId });
                return previous;
            }
            requireBudget();
            const rec = record.create({ type: ITEM_TYPE });
            const values = valuesFromBody(body);
            Object.keys(values).forEach((fieldId) => rec.setValue({ fieldId, value: values[fieldId] }));
            const id = rec.save();
            const response = ok(201, { id: Number(id) }, requestId);
            saveIdem(fullKey, response);
            return response;
        });

        const put = handle('PUT', (body, requestId) => {
            validate(body, ITEM_SPEC, { partial: true });
            const id = requireId(body.id);
            requireBudget();
            record.submitFields({ type: ITEM_TYPE, id, values: valuesFromBody(body) });
            return ok(200, { id: Number(id) }, requestId);
        });

        const del = handle('DELETE', (params, requestId) => {
            const id = requireId(params && params.id);
            requireBudget();
            record.delete({ type: ITEM_TYPE, id });
            return ok(200, { id: Number(id), deleted: true }, requestId);
        });

        return { get, post, put, delete: del };
    });
