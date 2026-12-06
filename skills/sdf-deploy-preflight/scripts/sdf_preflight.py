#!/usr/bin/env python3
"""Offline preflight for a SuiteCloud (SDF) project folder.

Reads manifest.xml, deploy.xml, Objects/ and FileCabinet/ and reports problems
that `suitecloud project:deploy` would otherwise find the slow way, or not at all:

  * deploy.xml paths that do not start with ~, do not exist, or exist only with
    different letter case (SDF paths are case sensitive)
  * broad paths (whole FileCabinet, whole project) and wildcards that match a lot
  * script objects whose <scriptfile> is missing from the project
  * script files and objects that exist but are not covered by deploy.xml
  * duplicate script ids, missing feature dependency for scripts, manifest typos
  * project size against the 50 MB compressed limit (raw size is an upper bound)

It never contacts NetSuite. It does not replace `suitecloud project:validate`,
which checks the project against an account.

Usage: python sdf_preflight.py PROJECT_DIR [--json] [--strict] [--max-files N]
Exit code: 1 on any ERROR (or any WARN with --strict), else 0.
"""
import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

SCRIPT_ROOTS = {
    "usereventscript", "clientscript", "scheduledscript", "mapreducescript",
    "restlet", "suitelet", "massupdatescript", "portlet", "workflowactionscript",
    "bundleinstallationscript", "sdfinstallationscript",
}
ACP_FILE_ROOTS = (
    "SuiteScripts/",
    "Templates/E-mail Templates/",
    "Templates/Marketing Templates/",
    "Templates/Web Site Hosting Files/",
)
SIZE_LIMIT_BYTES = 50 * 1024 * 1024
SCRIPTFILE_RE = re.compile(r"^\[(/[^\]]+)\]$")


class Finding(object):
    def __init__(self, level, code, message, where=""):
        self.level, self.code, self.message, self.where = level, code, message, where

    def as_dict(self):
        return {"level": self.level, "code": self.code, "message": self.message, "where": self.where}


def _parse(path):
    try:
        return ET.parse(path).getroot(), None
    except ET.ParseError as exc:
        return None, str(exc)


def _walk_files(base):
    for dirpath, _dirs, files in os.walk(base):
        for name in files:
            yield os.path.join(dirpath, name)


def resolve_case_sensitive(root, parts):
    """Walk parts under root comparing names case sensitively.

    Returns (path_or_None, case_mismatch). If a segment exists only with another
    letter case, returns (that path, True).
    """
    cur = root
    mismatch = False
    for part in parts:
        if not os.path.isdir(cur):
            return None, False
        names = os.listdir(cur)
        if part in names:
            cur = os.path.join(cur, part)
            continue
        alt = [n for n in names if n.lower() == part.lower()]
        if alt:
            cur = os.path.join(cur, alt[0])
            mismatch = True
            continue
        return None, False
    return cur, mismatch


def expand_path(project, raw, findings, where):
    """Return (set of absolute files covered, info dict). Adds findings."""
    covered = set()
    info = {"wildcard": False, "base": None}
    p = raw.strip()
    if "\\" in p:
        findings.append(Finding("WARN", "BACKSLASH", "path uses backslashes; use forward slashes: %s" % p, where))
        p = p.replace("\\", "/")
    if not p.startswith("~"):
        findings.append(Finding("ERROR", "PATH_NO_TILDE", "path must start with ~ (the project root): %s" % p, where))
        return covered, info
    rel = p[1:].lstrip("/")
    parts = [s for s in rel.split("/") if s]
    wildcard = bool(parts) and parts[-1] == "*"
    if any("*" in s for s in parts[:-1]) or (parts and "*" in parts[-1] and parts[-1] != "*"):
        findings.append(Finding(
            "WARN", "WILDCARD_FORM",
            "wildcard other than a final '*' segment is not documented by Oracle: %s" % p, where))
        return covered, info
    if wildcard:
        parts = parts[:-1]
        info["wildcard"] = True
    if not parts:
        findings.append(Finding(
            "ERROR", "BROAD_PATH",
            "path covers the whole project root: %s. Name the folders you mean to deploy." % p, where))
        base, mismatch = project, False
    else:
        base, mismatch = resolve_case_sensitive(project, parts)
    if base is None:
        findings.append(Finding("ERROR", "PATH_MISSING", "path does not exist in the project: %s" % p, where))
        return covered, info
    if mismatch:
        findings.append(Finding(
            "ERROR", "PATH_CASE",
            "path exists only with different letter case (SDF paths are case sensitive): %s" % p, where))
    info["base"] = base
    if os.path.isdir(base):
        if not wildcard:
            findings.append(Finding(
                "WARN", "DIR_NO_WILDCARD",
                "path is a folder without a trailing /*; list files or use /*: %s" % p, where))
        else:
            covered.update(_walk_files(base))
            if not covered:
                findings.append(Finding("WARN", "WILDCARD_EMPTY", "wildcard matches no files: %s" % p, where))
    else:
        covered.add(base)
    return covered, info


def _rel(project, path):
    return os.path.relpath(path, project).replace(os.sep, "/")


def read_manifest(project, findings):
    mpath = os.path.join(project, "manifest.xml")
    result = {"features": [], "objects": [], "files": [], "projecttype": None}
    if not os.path.isfile(mpath):
        findings.append(Finding("ERROR", "NO_MANIFEST", "manifest.xml not found at the project root", "manifest.xml"))
        return result
    root, err = _parse(mpath)
    if root is None:
        findings.append(Finding("ERROR", "MANIFEST_PARSE", "manifest.xml is not valid XML: %s" % err, "manifest.xml"))
        return result
    if root.tag != "manifest":
        findings.append(Finding("ERROR", "MANIFEST_ROOT", "root element is <%s>, expected <manifest>" % root.tag, "manifest.xml"))
    result["projecttype"] = root.get("projecttype")
    if result["projecttype"] not in ("ACCOUNTCUSTOMIZATION", "SUITEAPP"):
        findings.append(Finding(
            "WARN", "PROJECTTYPE",
            "projecttype is %r; expected ACCOUNTCUSTOMIZATION or SUITEAPP (check how the project was created)" % result["projecttype"],
            "manifest.xml"))
    deps = root.find("dependencies")
    if deps is not None:
        for f in deps.findall("./features/feature"):
            result["features"].append(((f.text or "").strip(), f.get("required")))
            if f.get("required") not in ("true", "false"):
                findings.append(Finding(
                    "WARN", "FEATURE_REQUIRED_ATTR",
                    "feature %s has required=%r; use \"true\" or \"false\"" % ((f.text or "").strip(), f.get("required")),
                    "manifest.xml"))
        for o in deps.findall("./objects/object"):
            result["objects"].append((o.text or "").strip())
        for fl in deps.findall("./files/file"):
            text = (fl.text or "").strip()
            result["files"].append(text)
            if not text.startswith("/"):
                findings.append(Finding(
                    "ERROR", "DEP_FILE_PATH",
                    "manifest file dependency must start with / (File Cabinet root): %s" % text, "manifest.xml"))
    return result


def read_objects(project, findings):
    """Return list of dicts for each XML file under Objects/."""
    out = []
    odir = os.path.join(project, "Objects")
    if not os.path.isdir(odir):
        return out
    seen = {}
    for path in sorted(_walk_files(odir)):
        if not path.lower().endswith(".xml"):
            continue
        root, err = _parse(path)
        rel = _rel(project, path)
        if root is None:
            findings.append(Finding("ERROR", "OBJECT_PARSE", "not valid XML: %s" % err, rel))
            continue
        scriptid = root.get("scriptid")
        entry = {"path": path, "rel": rel, "tag": root.tag, "scriptid": scriptid, "scriptfile": None}
        sf = root.find("scriptfile")
        if sf is not None and sf.text:
            entry["scriptfile"] = sf.text.strip()
        if scriptid:
            key = scriptid.lower()
            if key in seen:
                findings.append(Finding(
                    "ERROR", "DUP_SCRIPTID",
                    "scriptid %s is also defined in %s" % (scriptid, seen[key]), rel))
            else:
                seen[key] = rel
        out.append(entry)
    return out


def check_scriptfiles(project, objects, manifest, covered_files_n, findings):
    dep_files = set(manifest["files"])
    for obj in objects:
        if obj["tag"] not in SCRIPT_ROOTS:
            continue
        sf = obj["scriptfile"]
        if not sf:
            findings.append(Finding("WARN", "NO_SCRIPTFILE", "script object <%s> has no <scriptfile>" % obj["tag"], obj["rel"]))
            continue
        m = SCRIPTFILE_RE.match(sf)
        if not m:
            findings.append(Finding("INFO", "SCRIPTFILE_FORM", "scriptfile is not a [/path] reference, skipped: %s" % sf, obj["rel"]))
            continue
        fc_path = m.group(1)                       # e.g. /SuiteScripts/x.js
        parts = [s for s in fc_path.split("/") if s]
        local, mismatch = resolve_case_sensitive(os.path.join(project, "FileCabinet"), parts)
        if local is None or not os.path.isfile(local):
            if fc_path in dep_files:
                findings.append(Finding(
                    "INFO", "SCRIPTFILE_DEPENDENCY",
                    "%s is not in the project but is declared as a manifest dependency; it must exist in the target account" % fc_path,
                    obj["rel"]))
            else:
                findings.append(Finding(
                    "ERROR", "SCRIPTFILE_MISSING",
                    "scriptfile %s does not exist under FileCabinet/ and is not a manifest dependency" % fc_path, obj["rel"]))
            continue
        if mismatch:
            findings.append(Finding(
                "ERROR", "SCRIPTFILE_CASE",
                "scriptfile %s matches a project file only with different letter case" % fc_path, obj["rel"]))
        if os.path.normcase(local) not in covered_files_n:
            findings.append(Finding(
                "WARN", "SCRIPTFILE_NOT_DEPLOYED",
                "scriptfile %s is in the project but no deploy.xml <files> path covers it" % fc_path, obj["rel"]))


def check_features(objects, manifest, findings):
    has_script = any(o["tag"] in SCRIPT_ROOTS for o in objects)
    names = {n for n, _ in manifest["features"]}
    if has_script and "SERVERSIDESCRIPTING" not in names:
        findings.append(Finding(
            "WARN", "FEATURE_SERVERSIDESCRIPTING",
            "script objects exist but SERVERSIDESCRIPTING is not in manifest features. Run "
            "`suitecloud project:adddependencies` and review the result.", "manifest.xml"))
    local_ids = {(o["scriptid"] or "").lower() for o in objects}
    for dep in manifest["objects"]:
        if dep.lower() in local_ids:
            findings.append(Finding(
                "INFO", "DEP_OBJECT_LOCAL",
                "manifest depends on %s, which is also defined in this project" % dep, "manifest.xml"))


def check_roots(project, manifest, covered_files, findings):
    if manifest["projecttype"] != "ACCOUNTCUSTOMIZATION":
        return
    fc = os.path.join(project, "FileCabinet")
    for path in sorted(covered_files):
        if not path.startswith(fc):
            continue
        rel = _rel(fc, path)
        ok = rel.startswith(ACP_FILE_ROOTS) or (
            rel.startswith("Web Site Hosting Files/") and "/SSP Applications/" in rel)
        if not ok:
            findings.append(Finding(
                "WARN", "FILE_ROOT",
                "FileCabinet/%s is outside the folders Oracle lists for account customization projects" % rel,
                "FileCabinet/"))
            break  # one warning is enough; the fix is a folder decision


def preflight(project, max_files=200):
    findings = []
    project = os.path.abspath(project)
    if not os.path.isdir(project):
        return [Finding("ERROR", "NO_PROJECT", "not a directory: %s" % project)]
    manifest = read_manifest(project, findings)
    objects = read_objects(project, findings)

    dpath = os.path.join(project, "deploy.xml")
    covered_files, covered_objects = set(), set()
    if not os.path.isfile(dpath):
        findings.append(Finding("ERROR", "NO_DEPLOY", "deploy.xml not found at the project root", "deploy.xml"))
    else:
        root, err = _parse(dpath)
        if root is None:
            findings.append(Finding("ERROR", "DEPLOY_PARSE", "deploy.xml is not valid XML: %s" % err, "deploy.xml"))
        else:
            if root.tag != "deploy":
                findings.append(Finding("ERROR", "DEPLOY_ROOT", "root element is <%s>, expected <deploy>" % root.tag, "deploy.xml"))
            total_paths = 0
            for section in ("configuration", "files", "objects"):
                for sec in root.findall(section):
                    for p in sec.findall("path"):
                        total_paths += 1
                        raw = p.text or ""
                        where = "deploy.xml <%s> %s" % (section, raw.strip())
                        got, info = expand_path(project, raw, findings, where)
                        if len(got) > max_files:
                            findings.append(Finding(
                                "WARN", "BROAD_PATH",
                                "%s matches %d files (limit for this check: %d). Is that the intent?" % (raw.strip(), len(got), max_files),
                                where))
                        norm = raw.strip().replace("\\", "/")
                        if section == "files" and re.match(r"^~/?FileCabinet/?(\*)?$", norm):
                            findings.append(Finding(
                                "ERROR", "BROAD_PATH",
                                "%s covers the whole FileCabinet folder. Deploy a named subfolder such as ~/FileCabinet/SuiteScripts/<yourfolder>/*." % norm,
                                where))
                        if section == "files":
                            covered_files.update(got)
                        elif section == "objects":
                            covered_objects.update(got)
            if total_paths == 0:
                findings.append(Finding("WARN", "EMPTY_DEPLOY", "deploy.xml lists no <path> entries; nothing will deploy", "deploy.xml"))

    covered_objects_n = {os.path.normcase(x) for x in covered_objects}
    covered_files_n = {os.path.normcase(x) for x in covered_files}
    for obj in objects:
        if os.path.normcase(obj["path"]) not in covered_objects_n:
            findings.append(Finding(
                "WARN", "OBJECT_NOT_DEPLOYED",
                "object file is in the project but no deploy.xml <objects> path covers it", obj["rel"]))

    check_scriptfiles(project, objects, manifest, covered_files_n, findings)
    check_features(objects, manifest, findings)
    check_roots(project, manifest, covered_files, findings)

    total = 0
    for f in covered_files | covered_objects:
        try:
            total += os.path.getsize(f)
        except OSError:
            pass
    if total > SIZE_LIMIT_BYTES:
        findings.append(Finding(
            "WARN", "SIZE",
            "files listed in deploy.xml total %.1f MB raw; the compressed project limit is 50 MB. Move large assets to the File Cabinet by other means." % (total / 1048576.0),
            "deploy.xml"))
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("project", help="SuiteCloud project folder (contains manifest.xml and deploy.xml)")
    parser.add_argument("--json", action="store_true", help="print findings as JSON")
    parser.add_argument("--strict", action="store_true", help="exit 1 on WARN as well")
    parser.add_argument("--max-files", type=int, default=200, help="warn when one path matches more files than this")
    args = parser.parse_args(argv)
    findings = preflight(args.project, max_files=args.max_files)
    order = {"ERROR": 0, "WARN": 1, "INFO": 2}
    findings.sort(key=lambda f: (order[f.level], f.code))
    if args.json:
        print(json.dumps([f.as_dict() for f in findings], indent=2))
    else:
        if not findings:
            print("OK    no problems found (this is not a substitute for project:validate)")
        for f in findings:
            where = (" [%s]" % f.where) if f.where else ""
            print("%-5s %s: %s%s" % (f.level, f.code, f.message, where))
        counts = {lvl: sum(1 for f in findings if f.level == lvl) for lvl in order}
        print("\n%d error(s), %d warning(s), %d info" % (counts["ERROR"], counts["WARN"], counts["INFO"]))
    bad = any(f.level == "ERROR" for f in findings) or (args.strict and any(f.level == "WARN" for f in findings))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
