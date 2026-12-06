/**
 * @NApiVersion 2.1
 * @NModuleScope SameAccount
 *
 * Custom module (no @NScriptType): write and read CSV files with N/file.
 * Load it from a scheduled, Map/Reduce, Suitelet or User Event script with
 *   define(['./example_csv_file_helper'], (csv) => { ... })
 * Adjust the path to where you store the file.
 *
 * Units: file.create 0, File.save 20, file.load 10, appendLine 0, lines.iterator 0.
 * Server scripts only. Saving files in production needs the user's approval.
 * Test the file with a name containing a comma, a double quote and a line break.
 */
define(['N/file', 'N/error'], (file, error) => {

    const EOL = '\r\n';

    /**
     * Formats one value as a CSV field.
     * @param {*} value
     * @param {Object} [opts]
     * @param {boolean} [opts.guardFormulas] prefix ' when text starts with = + - @ (use for user-entered text, not numbers)
     */
    const csvField = (value, opts) => {
        if (value === null || value === undefined) {
            return '';
        }
        let text = String(value);
        if (opts && opts.guardFormulas && typeof value === 'string' && /^[=+\-@]/.test(text)) {
            text = "'" + text;
        }
        if (/[",\r\n]/.test(text) || /^\s|\s$/.test(text)) {
            return '"' + text.replace(/"/g, '""') + '"';
        }
        return text;
    };

    /** Formats an array of values as one CSV line, without the line ending. */
    const csvLine = (values, opts) => values.map((v) => csvField(v, opts)).join(',');

    /**
     * Creates a CSV file, appends rows, saves it, and returns the file internal id.
     * Rows are appended one at a time, so size is limited by File Cabinet limits, not the 10 MB memory limit.
     *
     * @param {Object} o
     * @param {string} o.name       file name, include a timestamp to avoid duplicates
     * @param {number} o.folder     File Cabinet folder internal id (use a script parameter)
     * @param {string[]} o.header   column names
     * @param {Iterable<Array>} o.rows  each row is an array of values
     * @param {string} [o.encoding] a file.Encoding key such as 'UTF_8'
     * @param {boolean} [o.guardFormulas]
     * @returns {number} file internal id
     */
    const writeCsv = (o) => {
        if (!o.folder) {
            throw error.create({ name: 'MISSING_FOLDER', message: 'A File Cabinet folder id is required.', notifyOff: true });
        }
        const opts = { guardFormulas: !!o.guardFormulas };
        const csvFile = file.create({
            name: o.name,
            fileType: file.Type.CSV,
            // Oracle's sample starts a CSV with the header and a newline, then appends rows.
            // Verify in your account whether appendLine adds the line ending itself.
            contents: csvLine(o.header, opts) + EOL,
            folder: Number(o.folder),
            encoding: o.encoding ? file.Encoding[o.encoding] : undefined
        });
        for (const row of o.rows) {
            csvFile.appendLine({ value: csvLine(row, opts) });
        }
        return csvFile.save();
    };

    /** Splits one complete CSV record (quotes balanced) into fields. */
    const parseRecord = (text) => {
        const fields = [];
        let current = '';
        let inQuotes = false;
        for (let i = 0; i < text.length; i++) {
            const ch = text[i];
            if (inQuotes) {
                if (ch === '"' && text[i + 1] === '"') {
                    current += '"';
                    i++;
                } else if (ch === '"') {
                    inQuotes = false;
                } else {
                    current += ch;
                }
            } else if (ch === '"') {
                inQuotes = true;
            } else if (ch === ',') {
                fields.push(current);
                current = '';
            } else {
                current += ch;
            }
        }
        fields.push(current);
        return fields;
    };

    /**
     * Reads a CSV file line by line, so files over 10 MB work. Quoted fields that contain
     * line breaks are re-joined before parsing.
     *
     * @param {number|string} fileId  internal id or path accepted by file.load
     * @param {Function} onRow        function(fields, rowNumber) return false to stop
     * @param {Object} [opts]
     * @param {boolean} [opts.hasHeader] skip the first record. Default true
     * @returns {number} number of records passed to onRow
     */
    const readCsv = (fileId, onRow, opts) => {
        const skipHeader = !opts || opts.hasHeader !== false;
        const csvFile = file.load({ id: fileId });
        let pending = '';
        let rowNumber = 0;
        let seenHeader = !skipHeader;
        csvFile.lines.iterator().each((line) => {
            const raw = String(line.value).replace(/\r$/, '');
            pending = pending ? pending + '\n' + raw : raw;
            const quoteCount = (pending.match(/"/g) || []).length;
            if (quoteCount % 2 !== 0) {
                return true; // inside a quoted field, keep joining
            }
            const record = pending;
            pending = '';
            if (record === '') {
                return true; // skip blank lines
            }
            if (!seenHeader) {
                seenHeader = true;
                return true;
            }
            rowNumber++;
            return onRow(parseRecord(record), rowNumber) !== false;
        });
        return rowNumber;
    };

    return { csvField, csvLine, writeCsv, readCsv, parseRecord };
});
