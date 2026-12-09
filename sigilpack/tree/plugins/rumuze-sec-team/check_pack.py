#!/usr/bin/env python3
"""The pack's own check: the ceilings, the sections and the sources, measured.

`sigilpack validate` owns the format and the shared ceilings. This covers what the
format cannot see: that every skill keeps the pack's tighter limits, that each
one carries its five sections, and that every source line names a URL and the
date it was read.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from sigilpack import core  # noqa: E402

MAX_DESC = 300
MAX_BODY_LINES = 90
MAX_REF_LINES = 160
REQUIRED = ("## Inputs", "## Procedure", "## Done when", "## When it fails", "## Sources")
URL = re.compile(r"https?://\S+")
DATE = re.compile(r"\b20\d\d-\d\d-\d\d\b")


def check(skill):
    problems = []
    c = skill["contract"]
    name = c["name"]
    desc = c["description"]
    body = skill["body"].decode("utf-8")
    lines = len(body.splitlines())

    if len(desc) > MAX_DESC:
        problems.append(f"description {len(desc)} chars, pack ceiling is {MAX_DESC}")
    if lines > MAX_BODY_LINES:
        problems.append(f"body {lines} lines, pack ceiling is {MAX_BODY_LINES}")
    for head in REQUIRED:
        if head not in body:
            problems.append(f"missing section {head}")

    sources = body.split("## Sources", 1)[-1] if "## Sources" in body else ""
    source_lines = [l for l in sources.splitlines() if l.strip().startswith("- ")]
    if not source_lines:
        problems.append("no source lines")
    for line in source_lines:
        if not URL.search(line):
            problems.append(f"source without a URL: {line.strip()[:60]}")
    if source_lines and not DATE.search(sources):
        problems.append("the sources section names no read date")

    ref_lines = 0
    for ref in c.get("references") or []:
        path = skill["dir"] / ref
        if not path.exists():
            problems.append(f"reference {ref} does not exist")
            continue
        n = len(path.read_text(encoding="utf-8").splitlines())
        ref_lines += n
        if n > MAX_REF_LINES:
            problems.append(f"{ref} is {n} lines, pack ceiling is {MAX_REF_LINES}")
    return problems, {"desc": len(desc), "lines": lines, "refs": len(c.get("references") or []),
                      "ref_lines": ref_lines}


def main(argv):
    only = None
    if "--skill" in argv:
        only = argv[argv.index("--skill") + 1]
    plugins = [p for p in core.load_plugins() if p["name"] == "rumuze-sec-team"]
    if not plugins:
        print("no rumuze-sec-team plugin found", file=sys.stderr)
        return 1
    skills = plugins[0]["skills"]
    if only:
        skills = [s for s in skills if s["name"] == only]
        if not skills:
            print(f"no skill named {only}", file=sys.stderr)
            return 1
    failures = 0
    print(f"{'skill':22} {'desc':>5} {'lines':>5} {'refs':>4} {'reflines':>8}")
    for skill in skills:
        problems, m = check(skill)
        print(f"{skill['name']:22} {m['desc']:5} {m['lines']:5} {m['refs']:4} {m['ref_lines']:8}")
        for problem in problems:
            failures += 1
            print(f"  fail: {problem}")
    print(f"\n{len(skills)} skills, {failures} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
