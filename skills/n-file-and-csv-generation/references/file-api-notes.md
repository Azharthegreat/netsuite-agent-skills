# N/file notes

From Oracle's N/file pages (see sources.md).

## Method summary

| Call | Units | Notes |
|---|---|---|
| `file.create(options)` | 0 | `name` and `fileType` required. Content held in memory max 10 MB |
| `File.save()` | 20 | Returns the file internal id as a number. Needs `folder` set. Streams any size within File Cabinet limits |
| `file.load(options)` | 10 | `id` is an internal id or path. 2 GB size limit |
| `file.delete(options)` | 20 | `id` required |
| `File.getContents()` | 0 | Max 10 MB in memory |
| `File.appendLine(options)` | 0 | `value` string. Text and CSV only. Line under 10 MB |
| `File.lines.iterator()` | 0 | `each(fn)`. Return true to continue, false to stop |
| `File.resetStream()` | 0 | Clears unsaved appended content and read state |
| `file.copy(options)` | not listed | No row in Oracle's governance table. Check before relying on it |
| `record.attach(options)` | 10 | N/record. Use type `file` for the attached file |

## file.create options

| Option | Type | Required | Notes |
|---|---|---|---|
| `name` | string | yes | Name and extension |
| `fileType` | `file.Type` | yes | Read-only after creation |
| `contents` | string | no | Base64 for binary files |
| `description` | string | no | Shows on the file record |
| `folder` | number | no | Must be set before `save()` |
| `encoding` | `file.Encoding` | no | See list below |
| `isInactive` | boolean | no | Default false |
| `isOnline` | boolean | no | "Available without login". Default false |

## file.Type values (Oracle list)

APPCACHE, AUTOCAD, BMPIMAGE, CERTIFICATE, CONFIG, CSV, EXCEL, FLASH, FREEMARKER, GIFIMAGE, GZIP, HTMLDOC, ICON, JAVASCRIPT, JPGIMAGE, JSON, MESSAGERFC, MP3, MPEGMOVIE, MSPROJECT, PDF, PJPGIMAGE, PLAINTEXT, PNGIMAGE, POSTSCRIPT, POWERPOINT, QUICKTIME, RTF, SCSS, SMS, STYLESHEET, SVG, TAR, TIFFIMAGE, VISIO, WEBAPPPAGE, WEBAPPSCRIPT, WORD, XMLDOC, XSD, ZIP.

`EXCEL` is a type value for an Excel file. Oracle's pages used here do not document building a workbook from rows with N/file. Write CSV unless you have a tested way to produce the workbook content.

## file.Encoding values

UTF_8, WINDOWS_1252, ISO_8859_1, GB18030, SHIFT_JIS, MAC_ROMAN, GB2312, BIG5.

## Errors seen on these calls

| Code | Raised by | Meaning |
|---|---|---|
| `SSS_MISSING_REQD_ARGUMENT` | create, save, load, delete | A required option is missing. On `save` it means `folder` was not set |
| `SSS_INVALID_TYPE_ARG` | create | `fileType` is invalid |
| `SSS_FILE_CONTENT_SIZE_EXCEEDED` | create, getContents, appendLine, iterator | Content or a line over 10 MB |
| `INVALID_KEY_OR_REF` | save | Folder does not exist or the user cannot access it |
| `INSUFFICIENT_PERMISSION` | load | Invalid internal id or no access |
| `RCRD_DSNT_EXIST` | load | Relative path invalid |
| `YOU_CANNOT_WRITE_TO_A_FILE_AFTER_YOU_BEGAN_READING_FROM_IT` | appendLine | Called after `lines.iterator()` |
| `YOU_CANNOT_READ_FROM_A_FILE_AFTER_YOU_BEGAN_WRITING_TO_IT` | lines.iterator | Called after `appendLine` |

## CSV rules used by the template

- A field is quoted when it contains a comma, a double quote, CR or LF, or has leading or trailing spaces.
- A double quote inside a quoted field is written as two double quotes.
- `null` and `undefined` become an empty field. Numbers are written without grouping separators.
- Dates: write one format on purpose (ISO `YYYY-MM-DD` is the safest for receivers). Do not rely on the account's date preference.
- Line ending: one style for the whole file. The template defaults to CRLF.
- Formula injection: a value starting with `=`, `+`, `-` or `@` can be run as a formula when opened in a spreadsheet. The template can prefix a single quote for user-entered text. Turn it off for numeric columns, or a negative number will get a quote.
