# Sources

Oracle NetSuite Help Center (docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/):

- SuiteCloud Project Deployment Preparation (deploy.xml: `~`, `*`, order, 50 MB limit, only listed
  items deployed, objects always replace account objects): `section_4737888643.html`
- SuiteCloud Project Structure and File Components (manifest.xml, deploy.xml roles, FileCabinet
  folder rules): `section_4724963992.html`
- SuiteCloud Project Validation: `section_4719750997.html`
- Account-Specific Values Validation in SuiteCloud Projects: `section_1528397245.html`
- Feature Dependencies for SDF Custom Objects (`required` attribute): `section_4718752626.html`
- Manually Defining Account Component Dependencies in the Account Customization Project Manifest
  (files and objects in `<dependencies>`, leading `/`): `section_1523378695.html`
- Referencing a Script File in a mapreducescript SDF Custom Object (`<scriptfile>[/SuiteScripts/...]</scriptfile>`): `subsect_157819752288.html`
- SuiteCloud CLI for Node.js Reference (command list): `chapter_155931263126.html`
- project:deploy `section_156044636320.html`, project:validate `section_156049843194.html`,
  project:package `section_159550971388.html`, object:import `section_156042181820.html`,
  file:import `section_156041963273.html`, object:list `section_156043303237.html`,
  file:list `section_156042966488.html`, object:update `section_156050566547.html`
- SuiteCloud CLI for Java Commands (end of support notice; `-server` option): `section_4788674371.html`
- Sandbox Refresh Impact on Bundles (SDF is the preferred way to carry changes over a refresh): `section_N3405932.html`

Community:
- Oracle community notice about removing local validation and the `--server` / `--validate`
  options from the Node.js CLI in 4.0.0. Not an Oracle docs page; confirm with `-h` on the
  installed CLI.

Not confirmed from Oracle pages and therefore phrased as script behaviour, not as Oracle fact:
- That `~/Folder/*` is recursive. The script assumes it is (the default `~/FileCabinet/SuiteScripts/*`
  deploys nested folders). Confirm with `suitecloud project:package`.
- `SERVERSIDESCRIPTING` as the feature ID for script objects (it appears in Oracle's WebStorm
  examples). `project:adddependencies` is the authority for the exact list.
