# Sources

Oracle NetSuite Help Center pages (https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- section_4205693274.html : N/file Module (member list, 10 MB in-memory note, streaming note, duplicate file name advice)
- section_4247974825.html : file.File object (folder before save, binary base64, CSV by line, unsaved file attachable to email)
- section_4223861820.html : file.create(options) (options, errors, 10 MB)
- section_4228999954.html : file.Type enum (value list)
- section_4228998505.html : file.Encoding enum (value list)
- section_4229270853.html : File.encoding property
- section_4229271179.html : File.save() (20 units, errors INVALID_KEY_OR_REF and SSS_MISSING_REQD_ARGUMENT)
- section_4229265810.html : File.folder property
- section_4226573892.html : file.delete(options) (20 units)
- section_4226574300.html : file.load(options) (10 units, id or path, 2 GB, errors)
- section_4229269811.html : File.getContents() (10 MB, error, size check, line iterator for large CSV)
- section_4769938149.html : File.appendLine(options) (text and CSV, line under 10 MB, errors)
- section_4769955095.html : File.lines.iterator() (each, true or false, errors)
- section_4769955125.html : File.resetStream()
- subsect_156779389752.html : sample, create and save a CSV file, reload it and parse its contents
- section_4267284169.html : record.attach(options) (10 units, type file)
- section_157072844224.html : SuiteScript 2.1 API Governance (file rows)
- article_0808012948.html : Return a File with Alternative Character Encoding (Suitelet response re-encodes text to UTF-8 by default, found via search, summary only)

## Not verified

- Whether `File.appendLine` adds the line terminator itself. Oracle's sample starts the file with `'date,amount\n'` and appends rows that read back as separate lines. Test with a small file.
- Which line ending `appendLine` uses when it does add one.
- What a same-name `save()` into the same folder does (overwrite, rename or error). Not covered in the pages used.
- Whether Excel shows UTF-8 text correctly without a BOM, and whether NetSuite can write a BOM. Not covered.
- The default `encoding` of a file created without one.
- File Cabinet size limits that apply to `File.save()` ("File Cabinet limits" is Oracle's phrase and the figure is not on the pages used).
- Which record types accept `record.attach` of a file. Oracle's general attach and detach page was not read. Community posts report `SSS_INVALID_ATTACH_RECORD_TYPE` for some pairs.
- `file.copy` governance. No row in Oracle's governance table.
- Whether `File.size` is populated for every loaded file (the email skill in this repository has the same note).
