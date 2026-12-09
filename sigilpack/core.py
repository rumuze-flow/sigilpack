"""Load, emit and validate skills and plugin packs. Standard library only."""
import json
import os
import re
import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent


def find_root():
    """(tree, mode): a checkout, SIGILPACK_ROOT, or the tree shipped inside the package."""
    candidates = []
    env = os.environ.get("SIGILPACK_ROOT")
    if env:
        candidates.append((Path(env).expanduser(), "checkout"))
    candidates.append((PACKAGE.parent, "checkout"))
    candidates.append((PACKAGE / "tree", "packaged"))
    for candidate, mode in candidates:
        if (candidate / "project.json").is_file():
            return candidate, mode
    print("error: no project.json found, so there is no skill tree to read. sigilpack runs from a "
          "checkout or an installed package that carries the tree; set SIGILPACK_ROOT to name one.",
          file=sys.stderr)
    raise SystemExit(2)


ROOT, MODE = find_root()

TREE_FILES = ("project.json", "SPEC.md")
TREE_DIRS = ("skills", "plugins", "bench")


def tree_snapshot(root):
    """Every file the package carries, so the shipped copy can be compared with the source."""
    out = {}
    for name in TREE_FILES:
        path = root / name
        if path.is_file():
            out[name] = path.read_bytes()
    for name in TREE_DIRS:
        for path in sorted((root / name).rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
                out[path.relative_to(root).as_posix()] = path.read_bytes()
    return out


def require_checkout(command):
    """Commands that write or check generated trees need a real checkout, not the packaged copy."""
    if MODE == "packaged":
        print(f"error: {command} needs a checkout of the repository. The installed package carries the "
              "entries and the install command, not a writable tree; clone the repository, or set "
              "SIGILPACK_ROOT to a checkout.", file=sys.stderr)
        raise SystemExit(2)
SKILLS = ROOT / "skills"
PLUGINS = ROOT / "plugins"

PROJECT = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
VERSION = "0.1.1"

TARGETS = ("claude-code", "codex", "antigravity", "gemini-cli", "agents")
PORTABLE_FIELDS = ("name", "description", "license", "compatibility", "metadata", "allowed-tools")
CEILINGS = {
    "description": 1024,
    "description_target": 400,
    "body_bytes": 24000,
    "body_lines": 500,
    "file_bytes": 46080,
    "file_lines": 800,
    "listing_chars": 8000,
    "listing_warn": 6400,
    "listing_tokens": 8000,
    "compatibility": 500,
}
STATUSES = ("draft", "reviewed", "stable")
FILESYSTEM = ("none", "read", "read-write")
FS_RANK = {"none": 0, "read": 1, "read-write": 2}
KEBAB = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
ABSOLUTE = re.compile(r"(/home/|/Users/|C:\\\\|/var/folders/)")
INJECTION = re.compile(r"!\x60")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

SKILL_KEYS = ("name", "description", "version", "license", "status", "owner",
              "targets", "runtime", "permissions", "references", "check", "measurement")
PLUGIN_KEYS = ("name", "version", "description", "license", "status", "owner",
               "targets", "skills", "permissions", "check", "basis")

SKILL_DIR = {
    "claude-code": "skills",
    "codex": ".agents/skills",
    "antigravity": "skills",
    "gemini-cli": ".agents/skills",
    "agents": ".agents/skills",
}


class SourceError(Exception):
    pass


# ---------------------------------------------------------------- loading

def _read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_skill(path, plugin=None):
    contract_path = path / "skill.json"
    if not contract_path.exists():
        raise SourceError(f"{path.name}: no skill.json")
    contract = _read_json(contract_path)
    body_path = path / "body.md"
    if not body_path.exists():
        raise SourceError(f"{path.name}: no body.md")
    return {
        "dir": path,
        "name": contract.get("name", path.name),
        "contract": contract,
        "body": body_path.read_bytes(),
        "plugin": plugin,
    }


def load_skills():
    if not SKILLS.exists():
        return []
    return [load_skill(p) for p in sorted(SKILLS.iterdir()) if p.is_dir()]


def load_plugin(path):
    manifest_path = path / "plugin.json"
    if not manifest_path.exists():
        raise SourceError(f"{path.name}: no plugin.json")
    manifest = _read_json(manifest_path)
    skills = []
    skill_root = path / "skills"
    for name in manifest.get("skills") or []:
        skill_path = skill_root / name
        if not skill_path.exists():
            raise SourceError(f"{path.name}: lists skill {name} but skills/{name} does not exist")
        skills.append(load_skill(skill_path, plugin=manifest.get("name", path.name)))
    return {"dir": path, "name": manifest.get("name", path.name), "manifest": manifest, "skills": skills}


def load_plugins():
    if not PLUGINS.exists():
        return []
    return [load_plugin(p) for p in sorted(PLUGINS.iterdir()) if p.is_dir()]


def all_skills(plugins):
    skills = load_skills()
    for plugin in plugins:
        skills.extend(plugin["skills"])
    return skills


# ---------------------------------------------------------------- emit

def runtime_summary(contract):
    rt = contract.get("runtime") or {}
    bits = [rt.get("interpreter") or "unspecified interpreter"]
    packages = rt.get("packages") or []
    bits.append("packages: " + ", ".join(packages) if packages else "no third-party packages")
    if rt.get("system"):
        bits.append("system: " + ", ".join(rt["system"]))
    bits.append("network: " + ("yes" if rt.get("network") else "no"))
    return "; ".join(bits)[: CEILINGS["compatibility"]]


def measurement_label(skill):
    """One line a host can show: the measurement, or the word unmeasured."""
    m = (skill["contract"].get("measurement") or {})
    if m.get("status") == "measured" and m.get("result"):
        return "measured: " + str(m["result"])[:160]
    return "unmeasured, no benefit claimed"


def metadata_map(skill, target):
    c = skill["contract"]
    perms = c.get("permissions") or {}
    rt = c.get("runtime") or {}
    return {
        "sigilpack.version": str(c.get("version", "")),
        "sigilpack.owner": str(c.get("owner", "")),
        "sigilpack.status": str(c.get("status", "")),
        "sigilpack.runtime": (str(rt.get("interpreter", "")) + " + " + str(len(rt.get("packages") or [])) + " packages"),
        "sigilpack.permissions": (
            "filesystem=" + str(perms.get("filesystem", "none"))
            + " network=" + str(bool(perms.get("network"))).lower()
            + " exec=" + str(len(perms.get("exec") or []))
            + " credentials=" + str(len(perms.get("credentials") or []))
        ),
        "sigilpack.source": PROJECT["slug"] + "/" + (("plugins/" + skill["plugin"] + "/") if skill.get("plugin") else "") + "skills/" + skill["name"],
        "sigilpack.measurement": measurement_label(skill),
        "sigilpack.target": target,
    }


def frontmatter(skill, target):
    c = skill["contract"]
    lines = ["---"]
    lines.append("name: " + json.dumps(c["name"]))
    lines.append("description: " + json.dumps(c["description"]))
    lines.append("license: " + json.dumps(c.get("license", "Apache-2.0")))
    lines.append("compatibility: " + json.dumps(runtime_summary(c)))
    lines.append("metadata:")
    for key, value in metadata_map(skill, target).items():
        lines.append("  " + key + ": " + json.dumps(value))
    lines.append("---")
    return "\n".join(lines) + "\n"


def skill_md(skill, target):
    return frontmatter(skill, target).encode("utf-8") + b"\n" + skill["body"]


def permissions_md(skill):
    c = skill["contract"]
    perms = c.get("permissions") or {}
    rt = c.get("runtime") or {}
    rows = [
        "# Permissions: " + c["name"],
        "",
        "| What | Value |",
        "| --- | --- |",
        "| filesystem | " + str(perms.get("filesystem", "none")) + " |",
        "| network | " + str(bool(perms.get("network"))).lower() + " |",
        "| exec | " + (", ".join("`" + e + "`" for e in perms.get("exec") or []) or "none") + " |",
        "| credentials | " + (", ".join(perms.get("credentials") or []) or "none") + " |",
        "",
        "## Runtime",
        "",
        "- interpreter: " + str(rt.get("interpreter", "unspecified")),
        "- packages: " + (", ".join(rt.get("packages") or []) or "none"),
        "- system: " + (", ".join(rt.get("system") or []) or "none"),
        "- network: " + ("yes" if rt.get("network") else "no"),
        "- notes: " + str(rt.get("notes", "")),
        "",
        "## Justification",
        "",
        (perms.get("justification") or "nothing beyond read access is requested"),
        "",
        "## Measurement",
        "",
    ]
    m = c.get("measurement") or {}
    if m.get("status") == "measured":
        rows += [
            "- with: " + str(m.get("with", "")),
            "- without: " + str(m.get("without", "")),
            "- method: " + str(m.get("method", "")),
            "- date: " + str(m.get("date", "")),
        ]
    else:
        rows += [
            "Unmeasured. This entry claims no saving until a with and without run exists.",
            "",
            "- planned method: " + str(m.get("method", "") or "none written yet"),
        ]
    rows.append("")
    if skill.get("plugin"):
        rows.insert(2, "Part of the `" + skill["plugin"] + "` plugin. Its permissions are inside the plugin's ceiling.")
        rows.insert(3, "")
    return "\n".join(rows).encode("utf-8")


def sidecar(skill, target):
    payload = {"target": target, "plugin": skill.get("plugin"), "contract": skill["contract"]}
    return (json.dumps(payload, indent=2, sort_keys=True) + "\n").encode("utf-8")


def skill_files(skill, target, prefix=""):
    base = prefix + SKILL_DIR[target] + "/" + skill["contract"]["name"]
    out = {
        base + "/SKILL.md": skill_md(skill, target),
        base + "/PERMISSIONS.md": permissions_md(skill),
        base + "/.sigilpack.json": sidecar(skill, target),
    }
    for rel in ("references", "scripts"):
        folder = skill["dir"] / rel
        if not folder.exists():
            continue
        for item in sorted(folder.rglob("*")):
            if item.is_file():
                key = base + "/" + str(item.relative_to(skill["dir"])).replace("\\", "/")
                out[key] = item.read_bytes()
    return out


def _desc(skills):
    return [s["contract"]["name"] for s in skills]


def plugin_manifests(target, plugin):
    m = plugin["manifest"]
    name = m["name"]
    payload = {
        "name": name,
        "description": m.get("description", ""),
        "version": m.get("version", VERSION),
        "author": {"name": m.get("owner", "Rumuz")},
        "license": m.get("license", "Apache-2.0"),
    }
    out = {}
    if target == "claude-code":
        out[".claude-plugin/plugin.json"] = json.dumps(payload, indent=2) + "\n"
    elif target in ("codex", "antigravity"):
        text = json.dumps(payload, indent=2) + "\n"
        out["plugin.json"] = text
        out[".codex-plugin/plugin.json" if target == "codex" else ".antigravity-plugin/plugin.json"] = text
    elif target == "gemini-cli":
        out["gemini-extension.json"] = json.dumps(
            {"name": name, "version": payload["version"], "description": payload["description"]},
            indent=2) + "\n"
    else:
        out["TEAM.md"] = _team_md(plugin)
    return out


def _team_md(plugin):
    m = plugin["manifest"]
    rows = ["# " + m["name"], "", m.get("description", ""), "", "| Skill | What it does |", "| --- | --- |"]
    for s in plugin["skills"]:
        rows.append("| `" + s["contract"]["name"] + "` | " + s["contract"]["description"].split(".")[0] + " |")
    rows.append("")
    rows.append("Each skill loads from `.agents/skills/<name>/SKILL.md`. Read `PERMISSIONS.md` beside it before use.")
    rows.append("")
    return "\n".join(rows)


def manifests(target, skills, plugins):
    names = _desc(skills)
    version = VERSION
    description = "Portable agent skills: one source, every host, checked before it ships."
    out = {}
    if target == "claude-code":
        plugin = {
            "name": "sigilpack",
            "description": description,
            "version": version,
            "author": {"name": "Rumuz"},
            "license": "Apache-2.0",
        }
        entries = [{
            "name": "sigilpack",
            "source": "./",
            "description": description,
            "skills": ["skills/" + n for n in names],
        }]
        for p in plugins:
            entries.append({
                "name": p["manifest"]["name"],
                "source": "./plugins/" + p["manifest"]["name"],
                "description": p["manifest"].get("description", ""),
                "skills": ["skills/" + s["contract"]["name"] for s in p["skills"]],
            })
        market = {"name": "sigilpack", "owner": {"name": "Rumuz"}, "plugins": entries}
        out[".claude-plugin/plugin.json"] = json.dumps(plugin, indent=2) + "\n"
        out[".claude-plugin/marketplace.json"] = json.dumps(market, indent=2) + "\n"
    elif target in ("codex", "antigravity"):
        payload = {"name": "sigilpack", "version": version, "description": description}
        text = json.dumps(payload, indent=2) + "\n"
        out["plugin.json"] = text
        out[".codex-plugin/plugin.json" if target == "codex" else ".antigravity-plugin/plugin.json"] = text
    elif target == "gemini-cli":
        out["gemini-extension.json"] = json.dumps(
            {"name": "sigilpack", "version": version, "description": description}, indent=2) + "\n"
    else:
        rows = ["# sigilpack", "", description, "", "| Skill | What it does | Needs |", "| --- | --- | --- |"]
        for s in skills:
            c = s["contract"]
            rows.append("| `" + c["name"] + "` | " + c["description"].split(".")[0].strip()
                        + " | " + (", ".join((c.get("runtime") or {}).get("packages") or []) or "nothing") + " |")
        for p in plugins:
            rows.append("")
            rows.append("## Plugin: " + p["manifest"]["name"])
            rows.append("")
            rows.append(p["manifest"].get("description", ""))
            rows.append("")
            rows.append("| Skill | What it does | Needs |")
            rows.append("| --- | --- | --- |")
            for s in p["skills"]:
                c = s["contract"]
                rows.append("| `" + c["name"] + "` | " + c["description"].split(".")[0].strip()
                            + " | " + (", ".join((c.get("runtime") or {}).get("packages") or []) or "nothing") + " |")
        rows.append("")
        rows.append("Each skill loads from `.agents/skills/<name>/SKILL.md`. Read `PERMISSIONS.md` beside it before use.")
        rows.append("")
        out["AGENTS.md"] = "\n".join(rows)
    return out


def build(target, skills=None, plugins=None):
    if target not in TARGETS:
        raise SourceError(f"unknown target {target}")
    skills = load_skills() if skills is None else skills
    plugins = load_plugins() if plugins is None else plugins
    files = manifests(target, skills, plugins)
    for skill in skills:
        if target in (skill["contract"].get("targets") or []):
            files.update(skill_files(skill, target))
    for plugin in plugins:
        if target not in (plugin["manifest"].get("targets") or []):
            continue
        prefix = "plugins/" + plugin["manifest"]["name"] + "/"
        for rel, content in plugin_manifests(target, plugin).items():
            files[prefix + rel] = content
        for skill in plugin["skills"]:
            if target in (skill["contract"].get("targets") or []):
                files.update(skill_files(skill, target, prefix=prefix))
    return files


def write(target, files, dist):
    written = []
    for rel, content in files.items():
        path = dist / target / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        data = content if isinstance(content, bytes) else content.encode("utf-8")
        path.write_bytes(data)
        written.append(path)
    return written


def listing_cost(skills):
    total = 0
    rows = []
    for skill in skills:
        c = skill["contract"]
        cost = len(c["name"]) + len(c["description"]) + len("skills/" + c["name"] + "/SKILL.md") + 3
        rows.append({
            "name": c["name"],
            "plugin": skill.get("plugin"),
            "description": len(c["description"]),
            "listing": cost,
            "body_bytes": len(skill["body"]),
            "body_lines": len(skill["body"].decode("utf-8", "replace").splitlines()),
        })
        total += cost
    return total, rows
