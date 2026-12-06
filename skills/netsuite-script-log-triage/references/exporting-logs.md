# Exporting script logs

## Account-wide: Script Execution Logs page
1. Go to Customization > Scripting > Script Execution Logs. (Oracle's page uses this plural path.)
2. Filter by log level, execution date range and script name. The page shows 30 days of logs.
3. Download the list as CSV (an Excel download is also offered). Oracle states that downloads
   "may be limited to 10,000 entries", so export one day or one incident window at a time and
   pass several files to `log_triage.py`.
4. Dates and times in the export use the time zone in your user preferences.

## One script: deployment page
Open the script deployment, go to the Execution Log subtab. The default view shows all log types
from the current day. Use Customize View to pick other dates, details, names and script types, then
export the list the same way.

## What to check before running the script
- Run `python scripts/log_triage.py export.csv --show-columns`. Oracle does not document the export's
  column names, so the script matches common ones and tells you what it found.
- If the header row is missing or the file uses semicolons, pass `--delimiter ";"`.
- If the details text is cut short, the export is truncated. Use a narrower filter and compare with
  the page.
- Logs written at Debug level can be missing when a script logs too much (the account limit is
  100,000 `N/log` calls per 60 minutes).

## Do not
- Do not share an export outside the team. Details fields often hold record ids, emails or payloads.
