# BFO and FreeMarker quirks

From Oracle's Advanced PDF/HTML Templates pages (see sources.md). Items marked "verify" came from search summaries, not a page read in full.

## Document skeleton

```xml
<?xml version="1.0"?>
<!DOCTYPE pdf PUBLIC "-//big.faceless.org//report" "report-1.1.dtd">
<pdf>
    <head>
    </head>
    <body>
        Hello, World!
    </body>
</pdf>
```

- `<pdf>` wraps everything, not `<html>`. When the template prints as HTML, `<pdf>` is converted to `<html>`.
- HTML5 declarations are not supported. CSS2 is.
- Close every element, self-close empty ones (`<br />`), quote every attribute.

## FreeMarker syntax that Oracle documents

| Need | Syntax |
|---|---|
| Body field | `${record.fieldid}` |
| Field label | `${record.fieldid@label}` |
| Bare link instead of an anchor | `${record.fieldid@url}` (verify) |
| Loop over lines | `<#list record.item as item> ... </#list>` |
| Zero-based loop index | `${item_index}` |
| Single line | `${record.item[1].itemName}` |
| Line count | `record.item?size` |
| Sublist that shares a field id | `<#list customer.currency@list as c>` |
| Record title | `${record@title}` |
| Escape HTML in data | `${value?html}` |
| Split text | `value?split("<br />")` |
| Condition | `<#if (a > b)>...</#if>`, parentheses around comparisons |
| Boolean or string for hidden fields | `<#if (x?is_boolean && x) || (x?is_string && x == "T")>` |
| FreeMarker markup inside a quoted HTML attribute | wrap in `<#--FM:BEGIN-->` and `<#--FM:END-->` |
| User preference signature (email templates) | `${preferences.message_signature}` |

## Formatting functions (nsformat)

| Function | Example | Output |
|---|---|---|
| `nsformat_date(date or string)` | `${nsformat_date("2018-12-04T10:40:00.000")}` | 12/4/2018 |
| `nsformat_datetime(...)` | same input | Dec 4, 2018 10:40:00 AM |
| `nsformat_time(...)` | same input | 10:40:00 AM |
| `nsformat_currency(number, "EUR")` | `${nsformat_currency(10.20, "EUR")}` | EUR 10,20 with the symbol |
| `nsformat_rate(number, "USD")` | `${nsformat_rate(32, "USD")}` | $32.00 |
| `nsformat_number(number, locale)` | `${nsformat_number(999999999.99, "cs_CZ")}` | 999 999 999,99 |
| `nsformat_percent(x)` | `${nsformat_percent("100")}` | 100% |
| `nsformat_boolean(x)` | `${nsformat_boolean("true")}` | Yes |

Empty string or null input gives an empty string. A date string ending in `Z` is converted to the account time zone, one without `Z` is not.

## Page behaviour

- `<pagenumber />` and `<totalpages />` resolve last, so FreeMarker cannot use them.
- Header and footer are macros in `<macrolist>`. Apply with `header`, `footer`, `background-macro` on `<body>`. Header and footer need `header-height` and `footer-height`.
- `<pbr />` starts a new page and can switch macros: `<pbr header="nlAltHeader" header-height="2.2in" footer="nlAltFooter" footer-height="0.3in" background-macro="nlAltWatermark" />`.
- Multiple headers cannot be created in WYSIWYG mode.
- Elements that split across pages: `table`, `ul`, `p`, `pre`, `ol`, `h1` to `h4`, `blockquote`. A `table` inside a `td` is cut off at the page bottom.
- A single row longer than a page can overflow and truncate. Oracle's fix for long text fields (over about 2,000 characters) is one row per paragraph with `?split`.
- Prefer flat tables with `table-layout="fixed"` and cell widths. Nested tables hurt performance.
- `&nbsp;` is not rendered. Use `<br />` or cell widths.
- `cellspacing` is not supported, use `cellmargin` (verify).
- Absolute positioning is not supported.

## Fonts, images, codes

Font from the File Cabinet:

```xml
<head>
  <link name="myfont" type="font" subtype="opentype"
        src="https://example.com/core/media/media.nl?id=123&amp;c=TSTDRV1234567&amp;h=EXAMPLEHASH&amp;_xt=.ttf"
        src-bold="https://example.com/core/media/media.nl?id=123&amp;c=TSTDRV1234567&amp;h=EXAMPLEHASH&amp;_xt=.ttf"
        bytes="2" />
  <style type="text/css"> * { font-family: myfont, sans-serif; } </style>
</head>
```

- Declare the font as `opentype` even for a `.ttf`. The page does not explain `bytes="2"`.
- Files used in a template need Available Without Login or Company-Wide Usage. With Company-Wide Usage use the `<@filecabinet>` directive in source. Otherwise the file is unusable at print time.
- Image: `<img src="https://example.com/path/logo.png" width="100px" />`. Escape `&` as `&amp;` in the URL. Use `?html` on field values used in `src`.
- Barcode or QR: `<barcode codetype="qrcode" showtext="false" height="150" width="150" value="${record.tranid}" />`.

## Custom data sources

Added by script with `addCustomDataSource` (see `n-render-pdf-from-script`). In the template, guard each alias: `<#if ALIAS?has_content> ${ALIAS.book.title} </#if>`. They do not show in the editor preview. JSON is converted to XML, so a property name cannot start with a digit. All values are strings.
