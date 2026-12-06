# Skins, exposed variables and Site Management Tools (SMT)

Sources are listed in `sources.md`. Anything not stated by Oracle is marked "verify in your account".

## Exposing a variable
Add an `editable()` call in a comment that starts immediately after the declaration. The preprocessor uses that
position to link the variable to its metadata.

| Property | Required | Meaning |
|---|---|---|
| `type` | yes | `color` (color picker) or `string` (font weight, font style, sizes, numbers, fonts) |
| `label` | no | Text shown in SMT. Without it SMT shows the Sass variable name |
| `description` | no | Long description |
| `options` | no | Array of `{"value": ..., "text": ...}`. SMT shows a dropdown. For colors each `value` must be a string |

Oracle's own samples use single quotes in some `text` values. Use double quotes so the JSON parses.

## Where the file must be wired
- A new Sass file must be listed in the theme `manifest.json` (`sass.files`, in dependency order) and imported
  by the entry point of every application where the variable should exist (Shopping, MyAccount, Checkout).
- A variable that should appear only for Checkout is imported only by the Checkout entry point.
- Test new variables in every application and open the Theme Skin Manager to confirm they show up.

## What slows or breaks the SMT preview
Oracle describes two compile stages: a frontend compile within about 2 seconds and a backend compile after about
5 seconds idle. Exposed variables that depend on these exist only in the backend and preview slowly:
user-defined function calls, `@if` statements, mixins that pass or group variables.

## Skins
- A skin is one JSON file in the theme `Skins/` directory. It maps exposed variable names to values.
  Oracle's tutorial adds an entry like `"$color-glowy": "red"` to each skin file. Copy the structure of the
  `skin1.json` that the fetch downloaded; the full file layout is not shown on the page read (verify in your account).
- `gulp theme:local` and `gulp theme:deploy` add a `skins` entry to the manifest for every file in `Skins/`.
  Each entry has `name` (label in the Theme Skin Manager, defaults to the file name, editable) and `file`.
- A theme can have any number of skins or none. With no skin files, SMT does not offer a skin choice, but exposed
  variables stay editable.
- Include only exposed variables. Others do not change when the skin is applied.
- Applying a skin after editing individual variables replaces those edits.
- SMT changes apply to the domain and do not overwrite the skin or the Sass. Only theme file edits are permanent.

## Which SMT editor
Oracle's help pages: Theme Customizer for Aconcagua and earlier, Theme Skin Manager for 2019.2 and later.
Confirm the name in your release.

## Local testing limit
Oracle states the local server shows frontend changes only. To see skins or SMT-exposed variables, deploy and
activate the theme (on a development domain).
