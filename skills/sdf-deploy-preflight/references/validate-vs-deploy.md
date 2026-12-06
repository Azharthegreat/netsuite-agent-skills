# project:validate versus project:deploy

| | `project:validate` | `project:deploy` |
|---|---|---|
| Changes the account | No | Yes |
| Needs an authenticated account | Yes in current Node.js CLI docs ("validates on the server") | Yes |
| What it checks | Project structure, object definitions, object dependencies; feature and file dependencies in the account; required fields and list values | Runs the same server-side validation first, then deploys |
| Account-specific values | Ignored unless `--accountspecificvalues WARNING|ERROR` is given (check your CLI version) | Reported as errors that stop the deploy unless `--accountspecificvalues WARNING` |
| Installation preferences | Ignored unless `--applyinstallprefs` (SuiteApp) | Same |
| Extra options | `-i`, `-l` log file, `-h` | `--dryrun` (non-interactive only), `-i`, `-l`, `-h` |

Points that bite:
- A passing validate is not a guarantee. Runtime behaviour, data, other deployments of the same
  script and unshipped changes in the account are outside it.
- Validate with the same auth ID you will deploy with. A pass against one account says nothing
  about another: dependencies are checked against the account you pointed at.
- Older docs and an Oracle community notice mention `project:validate --server` and
  `project:deploy --validate`, and say local validation is going away so those flags will have no
  effect from CLI 4.0.0. Run `suitecloud project:validate -h` and `suitecloud project:deploy -h`
  on the installed version and use only the options it lists.
- `--dryrun` on deploy previews without deploying. Use it in scripts and CI; still show the
  output to the user before the real deploy.
- The deploy log is the record. Keep it (`-l`) with the change.
- Account-specific values are values that only exist in one account (an employee, a role, a
  list value entered as an internal ID). With `WARNING` the deploy proceeds and the value may do
  nothing, or the wrong thing, in the target. Fix at the source where possible.

Order of local to remote checks:
1. `python scripts/sdf_preflight.py <project>`: seconds, offline.
2. `suitecloud project:package`: confirm the file list.
3. `suitecloud project:validate`: needs the account.
4. Diff against the target.
5. Ask. Then `suitecloud project:deploy`.
