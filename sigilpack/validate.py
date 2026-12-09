"""Checks for the source tree, the plugin layer and every emitted target."""
import argparse
import json
from pathlib import Path
import re
import sys

from . import bench, core


class Report:
    def __init__(self):
        self.rows = {}

    def row(self, scope, name):
        return self.rows.setdefault((scope, name), {"fail": [], "warn": [], "ok": 0})

    def ok(self, scope, name):
        self.row(scope, name)["ok"] += 1

    def warn(self, scope, name, msg):
        self.row(scope, name)["warn"].append(msg)

    def fail(self, scope, name, msg):
        self.row(scope, name)["fail"].append(msg)

    def check(self, cond, scope, name, msg):
        if cond:
            self.ok(scope, name)
        else:
            self.fail(scope, name, msg)
        return cond

    @property
    def failures(self):
        return sum(len(r["fail"]) for r in self.rows.values())

    @property
    def warnings(self):
        return sum(len(r["warn"]) for r in self.rows.values())

    def as_dict(self):
        return {
            "checks": sum(r["ok"] for r in self.rows.values()),
            "failed": self.failures,
            "warnings": self.warnings,
            "rows": [
                {"scope": s, "name": n, "ok": r["ok"], "fail": r["fail"], "warn": r["warn"]}
                for (s, n), r in sorted(self.rows.items())
            ],
        }

    def print(self, out=sys.stdout):
        for (scope, name), r in sorted(self.rows.items()):
            level = "FAIL" if r["fail"] else ("warn" if r["warn"] else "ok  ")
            print(f"{level} {scope:12} {name:22} {r['ok']} checks", file=out)
            for msg in r["fail"]:
                print(f"       fail: {msg}", file=out)
            for msg in r["warn"]:
                print(f"       warn: {msg}", file=out)
        total = sum(r["ok"] for r in self.rows.values())
        print(f"\n{total} checks, {self.failures} failed, {self.warnings} warnings", file=out)


def total_tokens(skills):
    """Rough token estimate: four characters per token. Good enough to catch a runaway catalog."""
    total, _ = core.listing_cost(skills)
    return total // 4


# A body that instructs something its contract does not declare. Each rule is a
# text match against the declared block, so the answer is the same every time and
# needs no model. The Sources section is excluded: a citation is a URL on purpose.
BODY_URL = re.compile(r"https?://\S+")
BODY_FETCH = re.compile(r"\b(curl|wget|fetch|download|requests\.get|urllib)\b", re.I)
BODY_PIP = re.compile(r"pip3? install\s+(?:-{1,2}[A-Za-z0-9-]+\s+)*['\"]?([A-Za-z0-9_.-]+)")
BODY_SECRET = re.compile(r"(os\.environ|os\.getenv|\$\{?[A-Z][A-Z0-9_]{2,}\}?|~/\.aws|~/\.ssh|~/\.netrc|\bid_rsa\b|(^|\s)\.env\b)")
BODY_WRITE = re.compile(
    r"(?<![-=])>\s*[`'\"]?(?:\.{0,2}/|~/|[A-Za-z0-9_.-]+/)[\w./-]*"
    r"|\b(?:write|save|create|append|output|record)\b[^\n]{0,40}?\b(?:to|into|at)\s+"
    r"[`'\"]?(?:\.{0,2}/|~/|[A-Za-z0-9_.-]+/)[\w./-]+",
    re.I)


def check_body_contract(skill, report):
    """The body must not instruct what the contract does not declare.

    Four rules, one per declared block: a URL fetch against `network`, a package
    install against `runtime.packages`, a secret read against `credentials`, and a
    path written against `filesystem`. Prose like "write the report" is not a path
    and does not trip the last one; `tests/test_body_contract.py` pins that.
    """
    c = skill["contract"]
    name = skill["name"]
    scope = "plugin:" + skill["plugin"] if skill.get("plugin") else "source"
    perms = c.get("permissions") or {}
    rt = c.get("runtime") or {}
    prose = skill["body"].decode("utf-8", "replace").split("## Sources", 1)[0]
    lines = list(enumerate(prose.splitlines(), 1))

    if perms.get("network") is False:
        for n, line in lines:
            if BODY_FETCH.search(line) and BODY_URL.search(line):
                report.fail(scope, name, f"body line {n} fetches a URL, permissions.network is false")

    declared = {re.split(r"[<>=!\[ ;]", str(p).strip())[0].lower()
                for p in (rt.get("packages") or []) + ((rt.get("optional") or {}).get("packages") or [])}
    for n, line in lines:
        for m in BODY_PIP.finditer(line):
            if m.group(1).lower() not in declared:
                report.fail(scope, name,
                            f"body line {n} says pip install {m.group(1)}, runtime does not declare it")

    if not (perms.get("credentials") or []):
        for n, line in lines:
            m = BODY_SECRET.search(line)
            if m:
                report.fail(scope, name,
                            f"body line {n} reads a secret ({m.group(0).strip()}), "
                            f"permissions.credentials is empty")

    if perms.get("filesystem") in ("read", "none"):
        for n, line in lines:
            m = BODY_WRITE.search(line)
            if m:
                report.fail(scope, name,
                            f"body line {n} writes a path ({m.group(0).strip()}), "
                            f"permissions.filesystem is {perms.get('filesystem')}")

    report.ok(scope, name)


def check_skill(skill, report, strict):
    name = skill["name"]
    scope = "plugin:" + skill["plugin"] if skill.get("plugin") else "source"
    c = skill["contract"]

    for key in core.SKILL_KEYS:
        report.check(key in c, scope, name, f"skill.json is missing {key}")
    report.check(bool(core.KEBAB.match(str(c.get("name", "")))), scope, name, "name is not kebab-case")
    report.check(c.get("name") == skill["dir"].name, scope, name, "name does not match the directory")

    desc = str(c.get("description", ""))
    report.check(0 < len(desc) <= core.CEILINGS["description"], scope, name,
                 f"description is {len(desc)} characters, ceiling is 1024")
    if len(desc) > core.CEILINGS["description_target"]:
        report.warn(scope, name, f"description is {len(desc)} characters, over our 400 target")

    status = c.get("status")
    report.check(status in core.STATUSES, scope, name, f"status {status!r} is not one of {core.STATUSES}")
    if status == "draft":
        if strict:
            report.fail(scope, name, "status is draft and --strict is set")
        else:
            report.warn(scope, name, "status is draft")

    targets = c.get("targets") or []
    report.check(bool(targets) and set(targets) <= set(core.TARGETS), scope, name,
                 f"targets must be a non-empty subset of {core.TARGETS}")

    rt = c.get("runtime")
    if not isinstance(rt, dict):
        report.fail(scope, name, "runtime block is missing")
    else:
        report.check(bool(rt.get("interpreter")), scope, name, "runtime.interpreter is empty")
        report.check(isinstance(rt.get("packages"), list), scope, name, "runtime.packages must be a list")
        report.check(isinstance(rt.get("network"), bool), scope, name, "runtime.network must be true or false")
        report.check(len(str(rt.get("notes", ""))) >= 10, scope, name, "runtime.notes is too short to be useful")
        report.check(isinstance(rt.get("system", []), list), scope, name, "runtime.system must be a list")
        optional = rt.get("optional")
        if optional is not None:
            report.check(isinstance(optional, dict), scope, name, "runtime.optional must be an object")
            if isinstance(optional, dict):
                report.check(isinstance(optional.get("packages", []), list), scope, name,
                             "runtime.optional.packages must be a list")
                report.check(isinstance(optional.get("system", []), list), scope, name,
                             "runtime.optional.system must be a list")
                report.check(not (set(optional.get("packages") or []) & set(rt.get("packages") or [])),
                             scope, name, "runtime.optional.packages repeats a required package")
                report.check(not (set(optional.get("system") or []) & set(rt.get("system") or [])),
                             scope, name, "runtime.optional.system repeats a required binary")

    perms = c.get("permissions")
    if not isinstance(perms, dict):
        report.fail(scope, name, "permissions block is missing")
    else:
        report.check(perms.get("filesystem") in core.FILESYSTEM, scope, name,
                     f"permissions.filesystem must be one of {core.FILESYSTEM}")
        report.check(isinstance(perms.get("network"), bool), scope, name, "permissions.network must be true or false")
        if perms.get("network") is True:
            report.check(len(str(perms.get("justification", ""))) >= 20, scope, name,
                         "network access needs a justification of 20 characters or more")
        if perms.get("filesystem") == "read-write":
            report.warn(scope, name, "filesystem is read-write, this shows in PERMISSIONS.md")
        for entry in perms.get("exec") or []:
            rel = str(entry).replace("python3 ", "", 1).strip()
            inside = (skill["dir"] / rel).exists() or (core.ROOT / rel).exists()
            report.check(inside, scope, name, f"exec entry {entry!r} names no file in the entry or the repo")
        if perms.get("credentials"):
            report.warn(scope, name, "declares credentials, this needs a human review")

    body = skill["body"]
    text = body.decode("utf-8", "replace")
    check_body_contract(skill, report)
    report.check(text.startswith("# "), scope, name, "body does not start with a level one heading")
    report.check(not text.startswith("---"), scope, name, "body starts with frontmatter, the emitter owns that")
    report.check(len(body) <= core.CEILINGS["body_bytes"], scope, name,
                 f"body is {len(body)} bytes, the preload ceiling is 24000")
    report.check(len(text.splitlines()) <= core.CEILINGS["file_lines"], scope, name,
                 f"body is {len(text.splitlines())} lines, ceiling is 800")
    if len(text.splitlines()) > core.CEILINGS["body_lines"]:
        report.warn(scope, name, f"body is {len(text.splitlines())} lines, over our 500 target")
    report.check(not core.ABSOLUTE.search(text), scope, name, "body contains an absolute path")
    if "~/" in text:
        report.warn(scope, name, "body references a home directory")
    if core.INJECTION.search(text):
        report.warn(scope, name, "body injects a shell command, hosts other than Claude Code strip it")

    for ref in c.get("references") or []:
        path = skill["dir"] / ref
        if not report.check(path.exists(), scope, name, f"reference {ref} does not exist"):
            continue
        data = path.read_bytes()
        report.check(len(data) <= core.CEILINGS["file_bytes"], scope, name,
                     f"{ref} is {len(data)} bytes, ceiling is 46080")
        report.check(len(data.decode("utf-8", "replace").splitlines()) <= core.CEILINGS["file_lines"],
                     scope, name, f"{ref} is over 800 lines")
        report.check(ref in text, scope, name, f"{ref} is declared but never linked from the body")

    report.check(bool(str(c.get("check", "")).strip()), scope, name, "check is empty")

    m = c.get("measurement")
    if not isinstance(m, dict):
        report.fail(scope, name, "measurement block is missing: every entry states a with and without run")
    else:
        status = m.get("status")
        report.check(status in ("measured", "unmeasured"), scope, name,
                     "measurement.status must be measured or unmeasured")
        report.check(len(str(m.get("method", "")).strip()) >= 20, scope, name,
                     "measurement.method must say how the run is done")
        if status == "measured":
            report.check(len(str(m.get("with", "")).strip()) >= 5, scope, name,
                         "a measured entry needs the with figure")
            report.check(len(str(m.get("without", "")).strip()) >= 5, scope, name,
                         "a measured entry needs the without figure")
            report.check(bool(core.DATE.fullmatch(str(m.get("date", "")))), scope, name,
                         "a measured entry needs the date of the run")
        else:
            report.warn(scope, name, "unmeasured: the entry claims no saving")


def check_plugin(plugin, report):
    m = plugin["manifest"]
    name = plugin["name"]
    scope = "plugin"

    for key in core.PLUGIN_KEYS:
        report.check(key in m, scope, name, f"plugin.json is missing {key}")
    report.check(bool(core.KEBAB.match(str(m.get("name", "")))), scope, name, "plugin name is not kebab-case")
    report.check(m.get("name") == plugin["dir"].name, scope, name, "plugin name does not match the directory")

    desc = str(m.get("description", ""))
    report.check(0 < len(desc) <= core.CEILINGS["description_target"], scope, name,
                 f"plugin description is {len(desc)} characters, target is 400")

    report.check(m.get("status") in core.STATUSES, scope, name, "plugin status is not a known value")
    targets = m.get("targets") or []
    report.check(bool(targets) and set(targets) <= set(core.TARGETS), scope, name,
                 f"plugin targets must be a non-empty subset of {core.TARGETS}")

    listed = m.get("skills") or []
    report.check(len(listed) >= 2, scope, name, "a plugin is a pack: list at least two skills")
    report.check(len(listed) == len(set(listed)), scope, name, "plugin lists a skill twice")
    report.check(len(plugin["skills"]) == len(listed), scope, name, "a listed skill failed to load")

    for skill in plugin["skills"]:
        sub = set(skill["contract"].get("targets") or [])
        report.check(sub <= set(targets), scope, name,
                     f"{skill['name']} targets {sorted(sub - set(targets))} that the plugin does not")

    perms = m.get("permissions") or {}
    report.check(perms.get("filesystem") in core.FILESYSTEM, scope, name, "plugin permissions.filesystem is invalid")
    report.check(isinstance(perms.get("network"), bool), scope, name, "plugin permissions.network must be true or false")
    ceiling_fs = core.FS_RANK.get(perms.get("filesystem", "none"), 0)
    execs = set(perms.get("exec") or [])
    creds = set(perms.get("credentials") or [])
    for skill in plugin["skills"]:
        sp = skill["contract"].get("permissions") or {}
        need_fs = core.FS_RANK.get(sp.get("filesystem", "none"), 0)
        report.check(ceiling_fs >= need_fs, scope, name,
                     f"{skill['name']} asks for filesystem {sp.get('filesystem')} above the plugin ceiling")
        report.check(not (sp.get("network") and not perms.get("network")), scope, name,
                     f"{skill['name']} asks for network access the plugin does not grant")
        missing = set(sp.get("exec") or []) - execs
        report.check(not missing, scope, name, f"{skill['name']} runs {sorted(missing)} outside the plugin grant")
        missing_creds = set(sp.get("credentials") or []) - creds
        report.check(not missing_creds, scope, name, f"{skill['name']} wants credentials {sorted(missing_creds)}")
    if perms.get("network") is True:
        report.check(len(str(perms.get("justification", ""))) >= 20, scope, name,
                     "a plugin granting network access needs a justification")

    basis = m.get("basis") or []
    report.check(len(basis) >= 2, scope, name, "basis needs at least two sources")
    for item in basis:
        report.check(isinstance(item, dict) and str(item.get("url", "")).startswith("http"),
                     scope, name, f"basis entry {item!r} carries no URL")

    report.check(bool(str(m.get("check", "")).strip()), scope, name, "plugin check is empty")


def check_target(target, skills, plugins, report):
    files = core.build(target, skills, plugins)
    manifest = {
        "claude-code": ".claude-plugin/plugin.json",
        "codex": "plugin.json",
        "antigravity": "plugin.json",
        "gemini-cli": "gemini-extension.json",
        "agents": "AGENTS.md",
    }[target]
    if manifest.endswith(".json"):
        if report.check(manifest in files, target, "manifest", f"{manifest} was not emitted"):
            try:
                json.loads(files[manifest])
                report.ok(target, "manifest")
            except json.JSONDecodeError as exc:
                report.fail(target, "manifest", f"{manifest} is not valid JSON: {exc}")
    else:
        report.check(manifest in files, target, "manifest", f"{manifest} was not emitted")
    if target == "gemini-cli":
        report.warn(target, "manifest", "gemini-extension.json schema is unconfirmed, three fields only")

    for plugin in plugins:
        if target not in (plugin["manifest"].get("targets") or []):
            continue
        prefix = "plugins/" + plugin["name"] + "/"
        for rel in core.plugin_manifests(target, plugin):
            report.check(prefix + rel in files, target, "plugin:" + plugin["name"],
                         f"{prefix + rel} was not emitted")

    for skill in skills:
        name = skill["name"]
        scope = "plugin:" + skill["plugin"] if skill.get("plugin") else target
        if target not in (skill["contract"].get("targets") or []):
            continue
        prefix = ("plugins/" + skill["plugin"] + "/") if skill.get("plugin") else ""
        base = prefix + core.SKILL_DIR[target] + "/" + name + "/SKILL.md"
        if not report.check(base in files, scope, name, f"{base} was not emitted"):
            continue
        text = files[base].decode("utf-8")
        if not report.check(text.startswith("---\n"), scope, name, "emitted SKILL.md has no frontmatter"):
            continue
        end = text.find("\n---\n", 4)
        block = text[4:end] if end > 0 else ""
        keys = [line.split(":", 1)[0] for line in block.splitlines() if line and not line.startswith(" ")]
        extra = [k for k in keys if k not in core.PORTABLE_FIELDS]
        report.check(not extra, scope, name, f"emitted frontmatter carries non-portable fields: {extra}")
        for required in ("name", "description", "license", "compatibility", "metadata"):
            report.check(required in keys, scope, name, f"emitted frontmatter is missing {required}")
        for line in block.splitlines():
            if line.startswith("compatibility: "):
                value = json.loads(line.split(": ", 1)[1])
                report.check(len(value) <= core.CEILINGS["compatibility"], scope, name,
                             "compatibility is over 500 characters")
        report.check(skill["body"] in files[base], scope, name, "emitted body differs from the source body")
        perms = prefix + core.SKILL_DIR[target] + "/" + name + "/PERMISSIONS.md"
        report.check(perms in files, scope, name, "PERMISSIONS.md was not emitted")


HOST_VERIFICATION = Path(__file__).resolve().parent.parent / "protocols" / "host-verification.json"


def check_host_verification(report, path=None):
    """Every target states how far it is verified, and against which document.

    The file is the claim. A target we have only checked against a host's
    documentation must say so, and must name what nobody has watched happen.
    """
    import re

    path = Path(path or HOST_VERIFICATION)
    scope, name = "protocols", "host-verification"
    if not report.check(path.exists(), scope, name, f"{path} is missing"):
        return
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        report.fail(scope, name, f"{path.name} is not valid JSON: {exc}")
        return
    report.check(bool(re.match(r"^\d{4}-\d{2}-\d{2}$", str(data.get("read_on", "")))),
                 scope, name, "read_on is not an ISO date")
    rows = {row.get("target"): row for row in data.get("targets", []) if isinstance(row, dict)}
    report.check(not sorted(set(rows) - set(core.TARGETS)), scope, name,
                 f"verification names targets that are not targets: {sorted(set(rows) - set(core.TARGETS))}")
    for target in core.TARGETS:
        if not report.check(target in rows, scope, name, f"no verification entry for {target}"):
            continue
        row = rows[target]
        verified_by = row.get("verified_by")
        report.check(verified_by in ("real-load", "documented-format"), scope, name,
                     f"{target}: verified_by is {verified_by!r}")
        report.check(bool(row.get("real_load")) == (verified_by == "real-load"), scope, name,
                     f"{target}: real_load and verified_by disagree")
        report.check(bool(str(row.get("load_path", "")).strip()), scope, name,
                     f"{target}: no load_path")
        report.check(bool(row.get("sources")), scope, name, f"{target}: no source document")
        for source in row.get("sources") or []:
            report.check(str(source).startswith("http"), scope, name,
                         f"{target}: source {source!r} is not a URL")
        report.check(bool(row.get("checks")), scope, name, f"{target}: says nothing about what was checked")
        report.check(bool(row.get("not_checked")), scope, name,
                     f"{target}: does not say what nobody checked")


def _cli_commands():
    """Every subcommand the parser accepts, so the reference cannot drift from the CLI."""
    from . import cli

    parser = cli.build_parser()
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            return list(action.choices)
    return []


def check_project(report, skills):
    """The project name has one home; everything else has to agree with it."""
    project = core.PROJECT
    pyproject = (core.ROOT / "pyproject.toml").read_text(encoding="utf-8")
    report.check(f'name = "{project["name"]}"' in pyproject, "project", "name",
                 "pyproject name does not match project.json")
    report.check(f'{project["script"]} = "{project["package"]}.cli:main"' in pyproject, "project", "name",
                 "pyproject console script does not match project.json")
    report.check(project["repo"].endswith(project["slug"]), "project", "name",
                 "the repo URL does not end with the slug")
    version = re.search(r'^version = "([^"]+)"', pyproject, re.M)
    found = version.group(1) if version else "missing"
    report.check(found == core.VERSION, "project", "version",
                 f"pyproject version {found} does not match sigilpack/core.py {core.VERSION}")
    for name in ("README.md", "SPEC.md", "CONTRIBUTING.md", "SECURITY.md", "CHANGELOG.md",
                 "LICENSE", "NOTICE"):
        report.check((core.ROOT / name).is_file(), "project", "docs", f"{name} is missing")
    changelog = core.ROOT / "CHANGELOG.md"
    if changelog.is_file():
        report.check(f"[{core.VERSION}]" in changelog.read_text(encoding="utf-8"), "project", "version",
                     f"CHANGELOG.md has no section for {core.VERSION}")
    packaged = core.PACKAGE / "tree"
    if report.check(packaged.is_dir(), "project", "package",
                    "sigilpack/tree is missing: run python3 tools/build_tree.py"):
        source, shipped = core.tree_snapshot(core.ROOT), core.tree_snapshot(packaged)
        differ = sorted(set(source) ^ set(shipped))
        differ += sorted(rel for rel in set(source) & set(shipped) if source[rel] != shipped[rel])
        report.check(not differ, "project", "package",
                     f"sigilpack/tree differs from the source in {len(differ)} files: run python3 tools/build_tree.py")
    cli_docs = core.ROOT / "docs" / "cli.md"
    if report.check(cli_docs.is_file(), "project", "docs", "docs/cli.md is missing"):
        text = cli_docs.read_text(encoding="utf-8")
        for command in sorted(_cli_commands()):
            report.check(f"`sigilpack {command}" in text, "project", "docs",
                         f"docs/cli.md does not document the {command} command")
    index = core.ROOT / "docs" / "README.md"
    if report.check(index.is_file(), "project", "docs", "docs/README.md is missing"):
        text = index.read_text(encoding="utf-8")
        for page in sorted((core.ROOT / "docs").glob("*.md")):
            if page.name != "README.md":
                report.check(page.name in text, "project", "docs",
                             f"docs/{page.name} is not linked from docs/README.md")
    readme = (core.ROOT / "README.md").read_text(encoding="utf-8")
    report.check(project["name"] in readme, "project", "name", "README does not name the project")
    meta = core.metadata_map(skills[0], "claude-code")
    report.check(meta["sigilpack.source"].startswith(project["slug"] + "/"), "project", "name",
                 "emitted metadata source does not start with the slug")
    tasks, _ = bench.load_tasks()
    problems = bench.validate_tasks(tasks, skills)
    report.check(not problems, "project", "bench", "task set is invalid: " + "; ".join(problems[:3]))
    report.check(len(tasks) >= len(skills), "project", "bench",
                 f"{len(tasks)} tasks for {len(skills)} entries, at least one per entry expected")


def run(targets=None, strict=False, plugin=None):
    report = Report()
    plugins = core.load_plugins()
    if plugin:
        plugins = [p for p in plugins if p["name"] == plugin]
        if not plugins:
            raise core.SourceError(f"no plugin named {plugin}")
    skills = core.load_skills() if not plugin else []
    for p in plugins:
        check_plugin(p, report)
        skills = skills + p["skills"]
    for skill in skills:
        check_skill(skill, report, strict)

    seen = {}
    for skill in skills:
        if skill["name"] in seen:
            report.fail("library", "names", f"duplicate skill name {skill['name']}")
        seen[skill["name"]] = True

    selected = core.TARGETS if not targets else tuple(targets)
    for target in selected:
        check_target(target, core.load_skills(), plugins, report)

    check_host_verification(report)
    check_project(report, skills)
    total, _ = core.listing_cost(skills)
    tokens = total_tokens(skills)
    report.check(total <= core.CEILINGS["listing_chars"], "library", "listing",
                 f"the emitted skill list is {total} characters, budget is 8000")
    report.check(tokens <= core.CEILINGS["listing_tokens"], "library", "listing",
                 f"the emitted skill list is about {tokens} tokens, the shared catalog budget is 20000")
    if total > core.CEILINGS["listing_warn"]:
        report.warn("library", "listing", f"the emitted skill list is {total} characters, over the 6400 warning line")
    return report
