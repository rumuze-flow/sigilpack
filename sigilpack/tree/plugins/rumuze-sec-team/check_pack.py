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
README = Path(__file__).resolve().parent / "README.md"
COST_START = "<!-- cost:start -->"
COST_END = "<!-- cost:end -->"
PER_TOKEN = 4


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


def rows(skills):
    """One row per skill: what it costs, read from its own files."""
    out = []
    for skill in skills:
        c = skill["contract"]
        body = skill["body"].decode("utf-8")
        refs = c.get("references") or []
        ref_lines = ref_chars = 0
        for ref in refs:
            path = skill["dir"] / ref
            if path.exists():
                text = path.read_text(encoding="utf-8")
                ref_lines += len(text.splitlines())
                ref_chars += len(text)
        row = {"name": c["name"], "desc": len(c["description"]),
               "lines": len(body.splitlines()), "chars": len(body),
               "tokens": len(body) // PER_TOKEN, "refs": len(refs),
               "ref_lines": ref_lines, "ref_tokens": ref_chars // PER_TOKEN}
        row["markdown"] = (f"| `{row['name']}` | {row['desc']} chars | {row['lines']} lines | "
                           f"{row['tokens']} | "
                           f"{'yes, %d lines' % row['ref_lines'] if refs else 'none'} |")
        out.append(row)
    return sorted(out, key=lambda r: r["name"])


def render_cost_section(rows):
    """The README's cost block, computed. Nothing in it is typed by hand."""
    desc = [r["desc"] for r in rows]
    lines = [r["lines"] for r in rows]
    tokens = [r["tokens"] for r in rows]
    with_ref = [r for r in rows if r["refs"]]
    out = [f"{len(rows)} skills. Descriptions run {min(desc)} to {max(desc)} characters; bodies run "
           f"{min(lines)} to {max(lines)} lines. A body costs {min(tokens)} to {max(tokens)} tokens at "
           f"{PER_TOKEN} characters per token, and its description adds at most "
           f"{(max(desc) + PER_TOKEN - 1) // PER_TOKEN} more: that is what a host holds once the entry "
           f"activates.",
           "", "| Skill | Description | Body | Tokens (/%d) | Reference |" % PER_TOKEN,
           "| --- | --- | --- | --- | --- |"]
    out += [r["markdown"] for r in rows]
    out += ["",
            f"{len(with_ref)} of the {len(rows)} carry a reference: {min(r['ref_lines'] for r in with_ref)} "
            f"to {max(r['ref_lines'] for r in with_ref)} lines, "
            f"{min(r['ref_tokens'] for r in with_ref)} to {max(r['ref_tokens'] for r in with_ref)} tokens "
            f"more if a reader opens it. No host opens one at load, so that cost is paid by choice."]
    return "\n".join(out)


def cost_problems(rows, text=None):
    """Compare the README's cost block with what the files say."""
    text = README.read_text(encoding="utf-8") if text is None else text
    if COST_START not in text or COST_END not in text:
        return [f"README has no cost block between {COST_START} and {COST_END}"]
    have = text.split(COST_START, 1)[1].split(COST_END, 1)[0].strip()
    want = render_cost_section(rows).strip()
    if have == want:
        return []
    problems = ["README cost block does not match the files"]
    have_lines, want_lines = have.splitlines(), want.splitlines()
    shown = 0
    for i in range(max(len(have_lines), len(want_lines))):
        h = have_lines[i] if i < len(have_lines) else "<no line>"
        w = want_lines[i] if i < len(want_lines) else "<no line>"
        if h != w and shown < 8:
            problems.append(f"  line {i + 1}: README has {h!r}, files say {w!r}")
            shown += 1
    return problems


def pack_rows():
    plugins = [p for p in core.load_plugins() if p["name"] == "rumuze-sec-team"]
    return rows(plugins[0]["skills"]) if plugins else []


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
    if "--print-cost" in argv:
        print(render_cost_section(rows(plugins[0]["skills"])))
        return 0
    failures = 0
    print(f"{'skill':22} {'desc':>5} {'lines':>5} {'refs':>4} {'reflines':>8}")
    for skill in skills:
        problems, m = check(skill)
        print(f"{skill['name']:22} {m['desc']:5} {m['lines']:5} {m['refs']:4} {m['ref_lines']:8}")
        for problem in problems:
            failures += 1
            print(f"  fail: {problem}")
    for problem in cost_problems(rows(plugins[0]["skills"])):
        failures += 1
        print(f"  fail: {problem}")
    print(f"\n{len(skills)} skills, {failures} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
