---
name: n-file-and-csv-generation
description: Writes and reviews SuiteScript 2.1 code that creates, saves, reads and attaches files with N/file, including CSV output with safe quoting and line endings. Covers file types, encoding, folder ids, the 10 MB in-memory limit, appendLine and lines.iterator for large files, record.attach, and governance cost. Use when a script must export a CSV, save a generated file to the File Cabinet, read a big CSV line by line, or throws SSS_FILE_CONTENT_SIZE_EXCEEDED, INVALID_KEY_OR_REF or SSS_MISSING_REQD_ARGUMENT.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# N/file and CSV Generation

A scheduled script builds a CSV with string concatenation and a customer name containing a comma shifts every column. Another saves a file without a folder and throws. A third calls `getContents()` on a 40 MB export and dies. This skill covers the call shapes, the limits, and a CSV writer and reader that quote correctly.

## When to use
- A script must create a file and save it to the File Cabinet, return it from a Suitelet, or attach it to a record or email.
- A CSV export has shifted columns, broken characters, or opens wrongly in Excel.
- A script must read a large CSV or text file.
- `file.create`, `File.save`, `file.load` or `getContents` throws.

## Workflow
1. **Pick the file type.** `fileType` is required and cannot change after creation. Use `file.Type.CSV` for CSV, `PLAINTEXT` for text, `JSON`, `XMLDOC`, `PDF` and so on (full list in `references/file-api-notes.md`). Binary content (PDF, images) must be base64 encoded in `contents`.
2. **Pick the folder.** `folder` is the File Cabinet folder internal id (Documents > Files > File Cabinet). Make it a script parameter or a lookup, not a hard-coded number. `File.save()` needs it set, or it throws `SSS_MISSING_REQD_ARGUMENT`. A folder that does not exist, or one the role cannot reach, gives `INVALID_KEY_OR_REF`.
3. **Name it so it does not collide.** Oracle recommends millisecond timestamps or random numbers in names to reduce duplicates, for example `export_20250101T101500123.csv`. What happens on a same-name save depends on the folder and your account (verify in your account).
4. **Choose the writing method by size.**
   - Small (well under 10 MB): build the text and pass it as `contents` to `file.create`.
   - Large: create the file with the header row, call `File.appendLine({ value })` for each row, then `save()` once. Each line must be under 10 MB. `appendLine` has no governance cost.
5. **Build CSV safely.** Quote every field that contains a comma, a double quote, CR or LF. Double any quote inside. Use one line ending throughout (RFC 4180 uses CRLF, many tools accept LF). Prefix cells that start with `=`, `+`, `-` or `@` if the file will be opened in a spreadsheet and the data is user-entered. `templates/csv-file-helper.js` has all of this.
6. **Set encoding on purpose.** `file.Encoding` values: `UTF_8`, `WINDOWS_1252`, `ISO_8859_1`, `GB18030`, `SHIFT_JIS`, `MAC_ROMAN`, `GB2312`, `BIG5`. If the receiver is a bank or ERP with a stated encoding, set it. Whether Excel shows UTF-8 text correctly without a byte order mark is not stated by Oracle (verify in your account with a name like "Zoë").
7. **Read large files by line.** `File.getContents()` loads into memory and is limited to 10 MB (`SSS_FILE_CONTENT_SIZE_EXCEEDED`). For CSV and text of any size use `file.load(...).lines.iterator().each(fn)`. Return `true` to continue, `false` to stop. Check `fileObj.size` before `getContents`.
8. **Do not mix reading and appending.** Calling `appendLine` after `lines.iterator()` throws `YOU_CANNOT_WRITE_TO_A_FILE_AFTER_YOU_BEGAN_READING_FROM_IT`, and the reverse throws `YOU_CANNOT_READ_FROM_A_FILE_AFTER_YOU_BEGAN_WRITING_TO_IT`. Call `File.resetStream()` or save first.
9. **Attach if needed.** `record.attach({ record: { type: 'file', id }, to: { type, id } })` costs 10 units and needs the file saved first. An unsaved `file.File` can be attached to an email directly (see `netsuite-email-from-script`).
10. **Budget the units.** `file.create` 0, `File.save` 20, `file.load` 10, `file.delete` 20, `appendLine` 0, `lines.iterator` 0, `getContents` 0, `record.attach` 10. A User Event has 1,000 units. A 100-file export belongs in a Map/Reduce (see `suitescript-mapreduce-builder`).
11. **Test.** Run in sandbox with a name containing a comma, a quote and a line break, a non-ASCII character, and an empty value. Open the result in a text editor and in the tool the consumer uses. Ask the user before saving or deleting files in production.

## Rules
- All N/file methods are server-script only.
- `file.create` holds content in memory, 10 MB maximum (`SSS_FILE_CONTENT_SIZE_EXCEEDED`). `File.save()` streams and is not subject to that limit, only File Cabinet limits.
- `file.load` accepts an internal id, an absolute path (`'Images/a.jpg'`) or a relative path (`'./x.csv'`, `'../x.csv'`) in the `id` property. File size limit 2 GB. Errors: `INSUFFICIENT_PERMISSION` for a bad id, `RCRD_DSNT_EXIST` for a bad relative path.
- `isOnline: true` makes the file downloadable without a NetSuite login. Default false. Never set it for data with personal or financial content.
- `lines.iterator()` and `appendLine` work on text and CSV files only.
- A quoted CSV field can contain a line break, so a naive line split breaks it. The reader template re-joins lines until the quotes balance.
- Returning a textual file from a Suitelet re-encodes it to UTF-8 by default. Oracle has a separate article on returning a file with another encoding.
- A saved file is not deleted when the script fails later. Clean up or reuse names.

## Output
1. The script or module, using the template, with the folder and file name rules stated.
2. The CSV column list and the quoting and encoding choices.
3. A units estimate and a size estimate, and the script type that fits.
4. A test plan with the awkward values above.
5. A line for anything not verified.

## Example
Request: "The nightly export drops into the wrong columns when a customer name has a comma, and a file over 10 MB crashes the reader."

Answer shape: the writer concatenates raw values. Replace it with `csvLine(values)` from the template, which quotes fields containing comma, quote or line break and doubles inner quotes. Create the file with the header, `appendLine` each row, and `save()` once into the folder id from a script parameter. The reader called `getContents()`: switch to `lines.iterator()` with the template's `readCsv`, which handles quoted line breaks and never loads the whole file. Sandbox test with `Smith, John "JJ"`, a value with a line break, and a 15 MB file.
