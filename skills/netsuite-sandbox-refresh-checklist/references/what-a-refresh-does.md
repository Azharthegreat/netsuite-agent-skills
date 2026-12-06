# What a refresh copies, clears and leaves

Source column: **Docs** = Oracle Help Center statement. **Reported** = community or partner
documentation, not stated by Oracle. **Inferred** = follows from a documented statement; check in
your account.

## Overwritten
| Item | Behaviour | Source |
|---|---|---|
| All sandbox content | Replaced with the source account's configuration, data, user passwords and customizations. Sandbox-only changes are lost | Docs |
| Previous sandbox | Deleted when the new copy is activated | Docs |
| Changes since the snapshot | Not in the new copy; save them outside the sandbox before activation | Docs |
| Custom fields, objects, scripts created only in the sandbox | Overwritten by production's state | Docs (general), Inferred (scripts) |
| Files in the File Cabinet | Replaced as part of the content; files that exist only in the sandbox are lost | Inferred |
| Email preferences of the sandbox | Revert to the sandbox email preferences set in production | Docs |
| Websites | Production websites are copied; sandbox-only websites are lost | Docs |
| Bundles created in the sandbox and not installed in production | Definition dropped | Docs |

## Not copied or cleared
| Item | What to do after | Source |
|---|---|---|
| TBA tokens | Create new tokens, update the external system | Docs |
| OAuth 2.0 authorized applications | Users re-authorize | Docs |
| OAuth 2.0 client credentials (M2M) setup | Create the mapping again; new Certificate ID, so new `kid` | Docs |
| Web store domains | Set up again, unique across all sandboxes | Docs |
| Hard-coded links | Not rewritten; use tags or placeholders that resolve per environment | Docs |
| Customer Center role assignments for customer users | Assign again for test customers | Docs |
| SAML configuration | Configure again | Docs |
| Payment processing profile credentials | Re-enter on every profile | Docs |
| System notes, deleted records | Gone | Docs |
| Workflow history logs and workflow instances | Gone | Docs |
| Campaign response history, Eliminate Intercompany Transaction tasks | Gone | Docs |
| SSN or TIN values | Use test numbers | Docs |

## Copied but changed or neutralised
| Item | Behaviour | Source |
|---|---|---|
| Scheduled SuiteScripts | Scheduled in production, disabled by default in the sandbox | Docs |
| Scheduled Map/Reduce scripts | Copied, not scheduled by default | Docs |
| Credit card numbers | Replaced with test numbers (for example 1111111111111117) | Docs |
| Alternative payment methods | Test mode on; no payment sent | Docs |
| Direct deposit, PayPal integration, UPS/FedEx labels | No actions taken | Docs |
| Integration records | Copied from production on refresh | Reported |
| Two-factor authentication | Shared with production, not reset | Docs |

## Copied and still live (treat as dangerous until checked)
- User event scripts, workflows, client scripts, RESTlets, Suitelets: active in the sandbox as in
  production. Editing a record can trigger them.
- Script parameters, custom records and company preferences that hold URLs, API keys, webhook
  targets, SFTP hosts, or email addresses. They arrive with production values.
- Real customer, vendor and employee email addresses. Email routing is the only barrier.
- User passwords from the source.
- Third-party SuiteApps that call external services from the sandbox with copied settings.

## Timing and process facts
- A refresh cannot be cancelled or modified after acceptance, and the sandbox cannot be restored.
- Accounts are not taken offline while the refresh is prepared; users can keep working until
  activation.
- Duration depends on data size, number of integrations and other refreshes in progress. The
  snapshot date is not guaranteed and depends on when the request starts processing.
- Do not request a refresh near a scheduled version upgrade.
- With an active sandbox license you can request a refresh whenever you need to; Oracle's FAQ
  gives no fixed limit.
- Administrators get an email when the new copy is ready; an administrator activates it on the
  Sandbox Accounts page.
