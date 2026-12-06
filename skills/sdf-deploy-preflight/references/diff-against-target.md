# Compare with the target account before deploying

Goal: find out what is live now, so a deploy does not silently erase an edit someone made in the
account. Do this in a scratch project. `object:import` and `file:import` overwrite local files
with the account's versions, so never point them at the working project.

## Steps
1. Make an empty scratch project of the same type, outside the repository (for example in a
   temp folder): `suitecloud project:create` (interactive), then set the same auth ID with
   `suitecloud account:setup` (browser login) or `suitecloud account:setup:ci`.
2. List what exists in the account for the objects you will deploy:
   `suitecloud object:list` (add `-i` for interactive type selection) and
   `suitecloud file:list`.
3. Import each object you are about to replace, by script ID:
   `suitecloud object:import --destinationfolder "/Objects" --scriptid customscript_example_mr --type ALL`
   Oracle's option text limits non-interactive mode to one script ID, but its own example passes two; check `suitecloud object:import -h` for your CLI version. In an account customization project the
   referenced SuiteScript files are imported too unless you add `--excludefiles`.
4. Import each file you are about to replace, one path per command, no wildcards:
   `suitecloud file:import --paths "/SuiteScripts/example/example_mr.js"`
5. Diff the scratch project against the working project:
   `git diff --no-index --stat scratch/Objects project/Objects`, then per file for details.
   Also diff `FileCabinet/SuiteScripts/...`.
6. Classify every difference:
   - Account is older than the project: expected, this is your change.
   - Account has something the project lacks (a deployment status, an added field, a changed
     parameter, a different audience): someone changed it live. Report it, ask which version wins.
   - Object in the project does not exist in the account: it will be created; check dependencies.
7. Record the diff summary in your answer. Do not paste whole XML into chat.

## Notes
- Imports and lists read the account but still need the user to have approved the auth ID.
  The deploy that follows is the step that stops for the user's yes.
- Script deployment status, schedule and audience live in the object XML. A sandbox deploy can
  flip a deployment from the status someone set by hand. Look at `<status>` and `<isdeployed>`.
- Custom record instances, saved searches that are not SDF objects, and data are not covered by
  an object diff.
- After a sandbox refresh, the account matches production as of the snapshot; diff against the
  account you are deploying to, not against what you remember.
- `object:update` overwrites project objects with the account's, for matching objects. Use it
  only on the scratch project, or deliberately when the account version should win.
