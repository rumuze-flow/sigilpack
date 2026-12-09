"""Check study run records against protocols/external-skill-study.md."""
import re
from pathlib import Path

HEADER_KEYS = ("run", "protocol", "skill", "vendor", "source",
               "source-revision", "read-on", "licence", "decision")
DECISIONS = ("adopt", "emit", "build", "skip")
TARGETS = ("claude-code", "codex", "antigravity", "gemini-cli", "agents")
SECTIONS = ("What it does", "Format and fields", "Packaging", "Discovery and install",
            "Limits", "Runtime", "Portability", "Worth learning", "What we would build", "Evidence")
DATE = re.compile(r"\b(20\d\d-\d\d-\d\d)\b")
SHA = re.compile(r"\b[0-9a-f]{7,40}\b")


def header(text):
    start = text.find("```")
    if start < 0:
        return None
    end = text.find("```", start + 3)
    if end < 0:
        return None
    out = {}
    for line in text[start + 3:end].splitlines():
        line = line.strip()
        if line and ":" in line:
            key, value = line.split(":", 1)
            out[key.strip()] = value.strip()
    return out


def sections(text):
    found, current, buffer = {}, None, []
    for line in text.splitlines():
        if line.startswith("## "):
            if current:
                found[current] = "\n".join(buffer).strip()
            current, buffer = line[3:].strip(), []
        elif current:
            buffer.append(line)
    if current:
        found[current] = "\n".join(buffer).strip()
    return found


def check_file(path):
    problems = []
    text = Path(path).read_text(encoding="utf-8")
    head = header(text)
    if head is None:
        return ["no header block"]
    for key in HEADER_KEYS:
        if not head.get(key):
            problems.append(f"header key {key} is missing or empty")
    if head.get("decision") not in DECISIONS:
        problems.append(f"decision {head.get('decision')!r} is not one of {DECISIONS}")
    if head.get("source") and not head["source"].startswith("http"):
        problems.append("source is not a URL")
    if head.get("read-on") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", head["read-on"]):
        problems.append("read-on is not a date in YYYY-MM-DD")
    revision = head.get("source-revision", "")
    if revision and not (SHA.search(revision) or DATE.search(revision)):
        problems.append("source-revision names neither a commit sha nor a date")
    if head.get("protocol") != "external-skill-study":
        problems.append("protocol is not external-skill-study")

    body = sections(text)
    for name in SECTIONS:
        if name not in body:
            problems.append(f"section {name!r} is missing")
        elif not body[name]:
            problems.append(f"section {name!r} is empty")

    seen = []
    for line in body.get("Portability", "").splitlines():
        item = line.strip()
        if not item.startswith(("- ", "* ")):
            continue
        item = item[2:]
        for target in TARGETS:
            if item.startswith(target + ":") or item.startswith(target + " :"):
                verdict = item.split(":", 1)[1].strip().split(" ")[0].strip(".,")
                if verdict not in ("unchanged", "rewrite", "blocked"):
                    problems.append(f"{target} verdict {verdict!r} is not unchanged, rewrite or blocked")
                seen.append(target)
    for target in TARGETS:
        if target not in seen:
            problems.append(f"portability has no verdict for {target}")

    evidence = [l for l in body.get("Evidence", "").splitlines() if l.strip().startswith(("- ", "* "))]
    if len(evidence) < 3:
        problems.append(f"evidence has {len(evidence)} bullets, at least 3 expected")
    for line in evidence:
        if "http" not in line:
            problems.append("an evidence bullet carries no URL")
            break
    for line in evidence:
        if not DATE.search(line):
            problems.append("an evidence bullet carries no read date")
            break
    return problems


def run(paths):
    files = []
    for item in paths or ["runs"]:
        path = Path(item)
        if path.is_dir():
            files.extend(sorted(path.glob("*.md")))
        elif path.exists():
            files.append(path)
        else:
            return [(str(path), ["no such file or directory"])]
    if not files:
        return [("runs", ["no run records found"])]
    return [(str(p), check_file(p)) for p in files]
