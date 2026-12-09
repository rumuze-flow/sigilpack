"""What the site knows, read from the repository.

Every number and every release fact on the site comes from here, and everything
here comes from git or from a file in the tree at a given tag. Nothing is typed
into a page by hand, so a new tag produces a new article with no editing.
"""

import json
import re
import subprocess
from pathlib import Path


def git(*args, cwd):
    proc = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args), proc.stderr.strip()))
    return proc.stdout


def git_file(ref, path, cwd):
    """The contents of `path` at `ref`, or None when the file is not there."""
    proc = subprocess.run(
        ["git", "show", "%s:%s" % (ref, path)], cwd=str(cwd), capture_output=True, text=True
    )
    return proc.stdout if proc.returncode == 0 else None


def _pyproject(text):
    def field(name):
        m = re.search(r'^%s\s*=\s*"([^"]*)"' % name, text, re.M)
        return m.group(1) if m else None

    return {
        "version": field("version"),
        "description": field("description"),
        "requires_python": field("requires-python"),
    }


def parse_changelog(text):
    """Sections of the entry for one version: [(heading, [bullet, ...]), ...]."""
    if not text:
        return []
    lines = text.split("\n")
    # Find the first "## [x.y.z]" section and stop at the next "## " line.
    start = None
    for i, line in enumerate(lines):
        if re.match(r"^##\s+\[?\d+\.\d+", line):
            start = i + 1
            break
    if start is None:
        return []
    body = []
    for line in lines[start:]:
        if re.match(r"^##\s+\S", line):
            break
        body.append(line)
    sections = []
    current = None
    for line in body:
        head = re.match(r"^###\s+(.*)$", line)
        if head:
            current = (head.group(1).strip(), [])
            sections.append(current)
            continue
        bullet = re.match(r"^-\s+(.*)$", line)
        if bullet and current is not None:
            current[1].append(bullet.group(1).strip())
            continue
        if current is not None and current[1] and line.startswith("  ") and line.strip():
            current[1][-1] += " " + line.strip()
    return [(h, items) for h, items in sections if items]


def _shortstat(text):
    m = re.search(r"(\d+) files? changed(?:, (\d+) insertions?\(\+\))?(?:, (\d+) deletions?\(-\))?", text or "")
    if not m:
        return {"files": 0, "insertions": 0, "deletions": 0}
    return {
        "files": int(m.group(1)),
        "insertions": int(m.group(2) or 0),
        "deletions": int(m.group(3) or 0),
    }


def _cost_numbers(raw):
    if not raw:
        return None
    data = json.loads(raw)
    catalogs = data.get("catalogs") or {}
    per_target = {}
    for target, payload in catalogs.items():
        entries = payload.get("entries") or []
        if entries:
            per_target[target] = entries[-1].get("cumulative_chars", 0)
    bodies = [e.get("body", {}).get("chars", 0) for e in data.get("targets", {}).get("claude-code", [])]
    return {
        "entries": data.get("entries", 0),
        "targets": len(data.get("targets") or {}),
        "catalog": per_target,
        "catalog_min": min(per_target.values()) if per_target else 0,
        "catalog_max": max(per_target.values()) if per_target else 0,
        "measured": data.get("measured_entries", 0),
        "body_min": min(bodies) if bodies else 0,
        "body_max": max(bodies) if bodies else 0,
    }


def load_entries(root):
    """Every entry in the source tree, core skills first, then packs."""
    entries = []
    for path in sorted((root / "skills").glob("*/skill.json")):
        entries.append((path, None))
    for pack in sorted((root / "plugins").glob("*/skills/*/skill.json")):
        entries.append((path := pack, pack.parts[-4]))
    out = []
    for path, pack in entries:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        out.append(
            {
                "name": data.get("name", Path(path).parent.name),
                "description": data.get("description", ""),
                "pack": pack,
                "status": data.get("status", ""),
                "permissions": data.get("permissions", {}),
            }
        )
    return out


def load_releases(root):
    """One record per tag, newest first, built from the tag and its tree."""
    tags = [t for t in git("tag", "--list", "v*", "--sort=v:refname", cwd=root).split() if t]
    releases = []
    for index, tag in enumerate(tags):
        prev = tags[index - 1] if index else None
        date = git("log", "-1", "--format=%cI", tag, cwd=root).strip()
        version = tag.lstrip("v")
        rng = "%s..%s" % (prev, tag) if prev else tag
        raw = git("log", "--format=%H%x1f%h%x1f%cI%x1f%s", rng, cwd=root)
        commits = []
        for line in raw.strip().split("\n"):
            if not line.strip():
                continue
            sha, short, when, subject = line.split("\x1f", 3)
            commits.append({"sha": sha, "short": short, "date": when, "subject": subject})
        diff = git("diff", "--shortstat", "%s..%s" % (prev, tag), cwd=root) if prev else ""
        if not prev:
            diff = git("show", "--shortstat", "--format=", tag, cwd=root)
        numbers = _cost_numbers(git_file(tag, "measurements/cost.json", root))
        pyproject = _pyproject(git_file(tag, "pyproject.toml", root) or "")
        releases.append(
            {
                "tag": tag,
                "version": version,
                "date": date,
                "prev": prev,
                "commits": commits,
                "changelog": parse_changelog(git_file(tag, "CHANGELOG.md", root)),
                "diff": _shortstat(diff),
                "numbers": numbers,
                "requires_python": pyproject["requires_python"],
            }
        )
    return list(reversed(releases))


def load_project(root):
    project = json.loads((root / "project.json").read_text(encoding="utf-8"))
    pyproject = _pyproject((root / "pyproject.toml").read_text(encoding="utf-8"))
    cost = _cost_numbers((root / "measurements" / "cost.json").read_text(encoding="utf-8"))
    head = git("rev-parse", "HEAD", cwd=root).strip()
    head_date = git("log", "-1", "--format=%cI", cwd=root).strip()
    targets = json.loads(git_file("HEAD", "measurements/cost.json", root) or "{}").get("targets", {})
    return {
        "project": project,
        "pyproject": pyproject,
        "cost": cost,
        "entries": load_entries(root),
        "head": head,
        "head_date": head_date,
        "targets": sorted(targets.keys()),
    }
