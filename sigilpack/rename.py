"""The project name lives in project.json. This lists and moves every other copy."""
import json
import re

from . import core

SKIP_DIRS = {".git", "__pycache__", "dist", "measurements", "node_modules"}
LEAVE = ("bench/results/", "runs/", "protocols/")
TEXT_SUFFIXES = {".md", ".py", ".json", ".toml", ".yml", ".yaml", ".txt", ".cfg", ""}


def text_files():
    for path in sorted(core.ROOT.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS or part.endswith(".egg-info") for part in path.parts):
            continue
        if path.suffix not in TEXT_SUFFIXES:
            continue
        yield path


def occurrences(needle):
    rows = []
    for path in text_files():
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        count = len(re.findall(re.escape(needle), text))
        if count:
            rows.append((str(path.relative_to(core.ROOT)), count))
    return rows


def check():
    rows = []
    for key in ("name", "slug", "package", "script"):
        value = core.PROJECT[key]
        for path, count in occurrences(value):
            rows.append({"key": key, "value": value, "path": path, "count": count,
                         "handled": not path.startswith(LEAVE)})
    return rows


def apply(new_name, new_slug=None, new_package=None, new_script=None, dry_run=False):
    new_slug = new_slug or new_name
    new_package = new_package or core.PROJECT["package"]
    new_script = new_script or core.PROJECT["script"]
    old = dict(core.PROJECT)
    changes = []
    project = dict(old)
    project.update({"name": new_name, "slug": new_slug, "package": new_package, "script": new_script,
                    "repo": old["repo"].replace(old["slug"], new_slug)})
    changes.append(("project.json", "rewrite the four name fields"))
    for path in text_files():
        rel = str(path.relative_to(core.ROOT))
        if rel.startswith(LEAVE) or rel in ("project.json", "measurements/cost.json"):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        updated = text
        for old_value, new_value in ((old["slug"], new_slug), (old["name"], new_name)):
            if old_value and old_value != new_value:
                updated = re.sub(re.escape(old_value), new_value, updated)
        if old["script"] != new_script:
            pattern = r"\brumuz\b" if old["script"] == "sigilpack" else re.escape(old["script"])
            updated = re.sub(pattern, new_script, updated)
        if old["package"] != new_package:
            updated = re.sub(r"\bfrom sigilpack\b", f"from {new_package}", updated)
            updated = re.sub(r"\bimport sigilpack\b", f"import {new_package}", updated)
        if updated != text:
            changes.append((rel, "text replaced"))
            if not dry_run:
                path.write_text(updated)
    if old["package"] != new_package:
        changes.append((f"{old['package']}/ -> {new_package}/", "directory rename, run: git mv"))
    if old["slug"] != new_slug:
        for plugin in sorted((core.ROOT / "plugins").glob(old["slug"] + "*")):
            if plugin.is_dir():
                changes.append((f"plugins/{plugin.name} -> plugins/{plugin.name.replace(old['slug'], new_slug, 1)}",
                                "directory rename, run: git mv"))
    if not dry_run:
        (core.ROOT / "project.json").write_text(json.dumps(project, indent=2) + "\n")
    return changes, []
