# Theme change checklist

Account: ________ (production / sandbox name)   Website: ________   Domain: ________
Theme name: ________   Previous version: ________   New version (dd.dd.dd): ________
Change type (theme only, not mixed with an extension release): ________

## Before
- [ ] Extension Manager snapshot: theme ________, extensions and versions ________, Status Complete
- [ ] Local work committed or backed up (fetch clears Workspace)
- [ ] `gulp theme:fetch` run, `git diff` read, unexpected changes explained
- [ ] Working on the custom theme copy, not a published theme

## Build
- [ ] Changes only under Workspace/<theme>/ (Modules, Overrides, Skins, assets)
- [ ] New Sass file listed in manifest sass.files and imported by each entry point needed
- [ ] New template file listed in manifest templates for each application needed
- [ ] Extras not edited; overrides keep original file names
- [ ] Exposed variables: comment directly after declaration, type color or string, double quotes
- [ ] Skins list only exposed variables
- [ ] version bumped; manifest diff reviewed (use --preserve-manifest after hand edits)
- [ ] `gulp validate` passes; `gulp theme:local` rerun after adding files or changing overrides

## Ship (stop and ask before each)
- [ ] Yes from user: deploy version ____ to account ____ domain ____
- [ ] `gulp theme:deploy` (flags used: ________)
- [ ] Yes from user: activate theme only; Extensions tab untouched
- [ ] Status Complete; whole-domain cache invalidation requested

## Verify (logged in as a test customer and logged out)
- [ ] Home, PLP, PDP, cart, checkout, My Account render
- [ ] Overridden extension pieces still show (extension active)
- [ ] Theme Skin Manager lists each exposed variable and skin; each changes the page
- [ ] Other extensions still active, same versions as the snapshot

## Rollback note
Previous theme version ____ ; previous activation list ____
