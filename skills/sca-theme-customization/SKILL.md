---
name: sca-theme-customization
description: Customize a SuiteCommerce or SuiteCommerce Advanced (SCA) theme with the Theme Developer Tools (gulp theme:fetch, theme:deploy --create, theme:local, theme:deploy, validate), override templates and Sass, override an active extension's HTML and Sass from the theme, expose Sass variables to Site Management Tools with editable(), write theme skins, and activate the theme without disturbing extensions. Use when a user asks to "change the SuiteCommerce theme", "override a template", "style the storefront", "add a theme skin", "make a color editable in Site Management Tools", "gulp theme:deploy", or asks whether a style change belongs in a theme or an extension.
license: MIT
metadata:
  author: Muhammad Azhar
  repository: https://github.com/Azharthegreat/netsuite-agent-skills
---
# SuiteCommerce / SCA theme customization

The pain: theme work looks like extension work (same gulp tool family, same manifest idea), so changes land in
the wrong place. A published theme cannot be edited in the account, `gulp theme:fetch` empties the workspace,
`gulp theme:local` cannot show skins, and a theme that overrides an extension quietly stops working when that
extension is not active. This skill sets the order of operations and the line between theme and extension.

## When to use
- Changing HTML templates or Sass of the storefront look and feel.
- Overriding the HTML or Sass of an active extension without editing the extension.
- Adding Sass variables administrators can edit in Site Management Tools (SMT), and skins that preset them.
- Deploying and activating a custom theme.
- Not for behaviour, data or new views (use `sca-extension-scaffold`), not for the extension deploy order
  (use `sca-extension-deploy-checklist`), not for the browser checks after activation (use
  `suitecommerce-storefront-verify`).

## Workflow
1. Decide theme or extension (table below). If the change is JavaScript, a new view, a service or a
   configuration field, stop here and use an extension.
2. Pin the target: account (production or which sandbox), website, domain, theme currently active. Work on a
   sandbox or development domain first. Use the root development directory that belongs to that account.
3. Confirm the tools. The Theme Developer Tools come from the SuiteCommerce tools bundle for your release
   (Oracle: "Set Up Theme Developer Tools"). Node.js and Gulp.js must be installed. Whether theme and extension
   tools are one download or two depends on the release: verify in your account.
4. Protect local work, then fetch: `gulp theme:fetch` (add `--account <id>` for account-specific domains,
   release 2021.2.1+, `<id>-sb1` style for a sandbox). Oracle warns the fetch clears the Workspace directory
   before it downloads. Commit or back up first, and read `git diff` afterwards. Authentication is a token the
   user approves in the browser. Never ask for or write tokens, secrets or passwords.
5. If the fetched theme is a published theme (Oracle's Base Theme or a SuiteApp theme), the tools force a new
   custom theme. Create it once: `gulp theme:deploy --create`. This is the first write to the account, so STOP and
   ask (account, website, name, version) before running it. Do not activate the copy yet.
6. Make the change in `Workspace/<THEME_DIRECTORY>/` only (see "Where each change goes").
7. Validate and test: `gulp validate`, then `gulp theme:local`. Open
   `http://<domain>/c.<ACCOUNT_ID>/<ssp-application>/shopping-local.ssp` (also `my_account-local.ssp`,
   `checkout-local.ssp`; `<ssp-application>` is `scs` for SuiteCommerce). Check the browser console.
   After adding a file or changing an override, run `gulp theme:local` again, because the watcher does not pick
   those up. Skins and SMT-exposed variables cannot be seen locally.
8. Bump `version` in the theme `manifest.json` (format `dd.dd.dd`). A new version per deploy keeps rollback possible.
9. STOP and confirm with the user: account, domain, theme name, version, sandbox or production. Then
   `gulp theme:deploy` (use `--preserve-manifest` if the manifest was edited by hand; `--source sass` or
   `--source templates,sass` for a narrow hot fix).
10. Deploy only uploads files. Activate in Commerce > Extensions > Extension Manager (Edit the domain's row,
    pick the theme, Activate). Follow `sca-extension-deploy-checklist` steps 3, 8 to 11: snapshot first, leave the
    Extensions tab untouched, wait for Complete, cache invalidation, verify while logged in and logged out.
11. Test SMT: open the Theme Skin Manager (Aconcagua and earlier use the Theme Customizer), confirm each exposed
    variable and each skin appears and changes the page. Only now is the work done.

## Theme or extension
| Change | Where | Why |
|---|---|---|
| Colors, fonts, spacing, layout of existing pages | Theme Sass | Themes own HTML and Sass |
| Edit markup of a core module template | Theme template (edit in its module) | Same |
| Edit markup or Sass of an active extension | Theme `Overrides/` copy | Extension code stays untouched |
| New view, new behaviour, API calls, services, configuration | Extension | Oracle: use themes for HTML and Sass |
| A value an admin changes without a developer | Theme variable with `editable()` | Appears in SMT |

## Where each change goes
- Core template or Sass: edit the file inside its module under `Workspace/<THEME_DIRECTORY>/Modules/`.
  Module folders carry a version suffix (`Home@<version>`); keep the names the fetch produced.
- Extension HTML or Sass: copy the file from `Workspace/Extras/Extensions/<extension>/Modules/<Module@version>/...`
  to `Workspace/<THEME_DIRECTORY>/Overrides/Modules/<Module@version>/...` (Oracle's example drops the
  `Extensions/<extension>/` level), keep the file name unchanged, edit the copy. Match the structure your fetch
  produced if it differs.
  Never edit `Extras`. Asset files cannot be overridden; add new assets to the theme and reference them with the
  theme asset helpers. Deploy adds the `override` entries to the manifest for you.
- New Sass file: create it in a module, list it in the manifest `sass.files` in dependency order, and import it
  from the entry point of each application it affects (`shopping.scss`, `myaccount.scss`, `checkout.scss`).
  Oracle: a file that affects only one application is imported only by that application's entry point.
- New template file: list it in the manifest `templates` block for the right application. Do not create any file
  or folder that shares a name with another, even in a different place (the exception is overrides).
- Editable variable: see `templates/_example-variables.scss`. Rules in the next section.
- Skin: one JSON file per skin in `Skins/`; see `templates/skin.example.json` and `references/skins-and-smt.md`.

## Rules
- Fetch clears the Workspace and the published theme cannot be overwritten. Work on the custom copy, never on
  the published theme name.
- `gulp theme:local` and `gulp theme:deploy` rewrite `manifest.json`. Use `--preserve-manifest` after hand edits,
  and review the manifest diff before deploying.
- `editable()` must be in a comment that starts immediately after the variable declaration. `type` is `color` or
  `string` only (use `string` for numbers and fonts). Use double quotes inside the JSON.
- Keep exposed variables simple. Oracle warns that user-defined functions, `@if` and mixins around an exposed
  variable force the slower backend compile in the SMT preview.
- Global variables belong in the Base Theme's BaseSassStyles module; a variable used by one module belongs in
  that module.
- A skin lists only exposed variables. A non-exposed variable in a skin has no effect. Applying a skin after
  editing variables in SMT discards those edits.
- SMT edits do not change the theme files or the skin. To make a change permanent, edit the theme and deploy.
- Extension overrides ship with the theme but apply only while the overridden extension is active on that
  domain. If you later activate a new extension, the theme must be updated to override it. Oracle does not say
  what happens when the extension itself is updated: diff the extension's new Sass and HTML against your override
  after every extension update.
- Limit files and folders at one level to 100 (Oracle best practice).
- One theme is active per domain. Some themes need their companion theme extension active; never untick it.
  SuiteCommerce MyAccount supports only the SC Base Theme and compatible custom themes.
- Use a development domain for every activation before a live site.

## Do not mix theme and extension deploys
Keep a theme release and an extension release as separate changes, separate versions, separate activations:
- They are separate records with separate tools (`theme:deploy` and `extension:deploy`) and separate version numbers.
  A combined change cannot be rolled back one half at a time.
- One Activate click applies the whole selection for a domain. A theme activation that also changes extensions
  can deactivate or replace an extension by accident (see `sca-extension-deploy-checklist`).
- Theme overrides depend on extension versions and activation state, so an extension release can break a
  theme that did not change.
- Fetch for either tool replaces local copies, so uncommitted work in one workspace is lost when you fetch for the
  other.
- When both must change, ship the extension first (new markup and classes), then the theme (styles and overrides),
  verify between them, and record both versions in the rollback note. Verify this order against your own site.
- Do not run `gulp reactivate`, `--reactivate` or `reactivate --update` to "fix" a theme: they reactivate
  every theme and extension on the site, and `--update` moves them to the latest versions.

## Output
- The tree of files changed under `Workspace/<THEME_DIRECTORY>/` and the exact commands run.
- The `manifest.json` diff (version, skins, override entries).
- The list of exposed variables, with `label`, `type` and default, and the skins that set them.
- The Extension Manager snapshot before and after, and the verification result per page type.
- A list of anything not verified (for example, skins and SMT behaviour on the user's release).

## Example
Request: "Make the primary button color editable in SMT and give us a dark skin."
Answer shape: confirm release and active theme; `gulp theme:fetch`; the fetched theme is published, so ask,
then `gulp theme:deploy --create` to make `AcmeTheme`; find the button color variable in BaseSassStyles and add the
`editable()` comment right after it (or add a new variable and use it in the button Sass); add
`Skins/dark.json` setting only exposed variables; `gulp validate`, `gulp theme:local`, note that the skin cannot be
seen locally; bump to 1.0.1; stop and ask "deploy AcmeTheme 1.0.1 to the dev domain of account TSTDRV1234567?";
deploy; activate theme only; cache invalidation; open the Theme Skin Manager and confirm the variable and the
skin; production waits for a separate yes.
