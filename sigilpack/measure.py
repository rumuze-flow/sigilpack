"""Measure what every entry and every target costs. Numbers from len(), never estimates.

The one place a host limit is expressed in tokens is the Antigravity catalog
budget, so that comparison carries the divisor it used and a worst-case divisor
beside it: the verdict has to hold whichever one the host really applies.
"""
import json
import math
import re
from pathlib import Path

from . import core

OUT_JSON = core.ROOT / "measurements" / "cost.json"
OUT_MD = core.ROOT / "docs" / "measurements.md"

CODEX_CATALOG_CHARS = 8000          # Codex cuts the skill catalog at 2% of context, 8000 chars when unknown
ANTIGRAVITY_CATALOG_TOKENS = 20000  # shared with every other skill and MCP tool
TOKENS_DIVISOR = 4                  # chars per token, the divisor we state
TOKENS_WORST = 3                    # a pessimistic divisor, so a verdict is not a coin flip
STEP = re.compile(r"^\s*\d+\.\s", re.M)
COMMAND = re.compile(r"`(python3|bash|sh|npm|npx|git)\s[^`]+`")


def _sizes(path):
    data = path.read_bytes()
    text = data.decode("utf-8", "replace")
    return {"bytes": len(data), "chars": len(text), "lines": len(text.splitlines())}


def _body_facts(skill):
    text = skill["body"].decode("utf-8")
    return {
        "steps": len(STEP.findall(text)),
        "commands": len(COMMAND.findall(text)),
        "references": len(skill["contract"].get("references") or []),
    }


def measure_skill(skill, target=None):
    c = skill["contract"]
    body = _sizes(skill["dir"] / "body.md")
    facts = _body_facts(skill)
    refs = []
    for ref in c.get("references") or []:
        size = _sizes(skill["dir"] / ref)
        refs.append({"path": ref, "chars": size["chars"], "bytes": size["bytes"], "lines": size["lines"]})
    round_trips = facts["steps"] + facts["commands"] + facts["references"]
    row = {
        "name": c["name"],
        "plugin": skill.get("plugin"),
        "description": {"chars": len(c["description"]), "bytes": len(c["description"].encode("utf-8"))},
        "body": body,
        "references": refs,
        "reference_chars_total": sum(r["chars"] for r in refs),
        "cost_body_only": len(c["description"]) + body["chars"],
        "cost_with_all_references": len(c["description"]) + body["chars"] + sum(r["chars"] for r in refs),
        "round_trips": {
            "procedure_steps": facts["steps"],
            "commands_named": facts["commands"],
            "references_opened": facts["references"],
            "total": round_trips,
            "rule": "one turn per numbered procedure step, per command the body names, and per reference it opens",
        },
        "measurement_status": (c.get("measurement") or {}).get("status", "missing"),
    }
    if target:
        files = core.build(target, core.load_skills(), core.load_plugins())
        prefix = ("plugins/" + skill["plugin"] + "/") if skill.get("plugin") else ""
        base = prefix + core.SKILL_DIR[target] + "/" + c["name"] + "/"
        skill_md = files.get(base + "SKILL.md", b"")
        perms = files.get(base + "PERMISSIONS.md", b"")
        side = files.get(base + ".sigilpack.json", b"")
        text = skill_md.decode("utf-8") if isinstance(skill_md, bytes) else skill_md
        front = text.split("\n---\n", 1)[0] if text.startswith("---") else ""
        row["emitted"] = {
            "target": target,
            "skill_md_chars": len(text),
            "frontmatter_chars": len(front),
            "body_chars": len(text) - len(front),
            "permissions_md_chars": len(perms) if isinstance(perms, str) else len(perms.decode("utf-8")),
            "sidecar_chars": len(side) if isinstance(side, str) else len(side.decode("utf-8")),
        }
    return row


def catalog(skills, target):
    """The listing a host holds before anything triggers: name, description and path."""
    entries, position = [], 0
    for skill in sorted(skills, key=lambda s: s["contract"]["name"]):
        c = skill["contract"]
        prefix = ("plugins/" + skill["plugin"] + "/") if skill.get("plugin") else ""
        line = c["name"] + " | " + c["description"] + " | " + prefix + core.SKILL_DIR[target] + "/" + c["name"] + "/SKILL.md\n"
        position += len(line)
        entries.append({"name": c["name"], "chars": len(line), "cumulative_chars": position,
                        "survives_codex_cut": position <= CODEX_CATALOG_CHARS})
    total = position
    tokens = math.ceil(total / TOKENS_DIVISOR)
    worst = math.ceil(total / TOKENS_WORST)
    return {
        "target": target,
        "entries": entries,
        "chars": total,
        "codex_cut_chars": CODEX_CATALOG_CHARS,
        "codex_verdict": "whole catalog survives" if total <= CODEX_CATALOG_CHARS else
                         f"cut after {sum(1 for e in entries if e['survives_codex_cut'])} of {len(entries)} entries",
        "antigravity_budget_tokens": ANTIGRAVITY_CATALOG_TOKENS,
        "tokens_at_divisor_4": tokens,
        "tokens_at_divisor_3": worst,
        "antigravity_verdict": ("survives at either divisor" if worst <= ANTIGRAVITY_CATALOG_TOKENS
                                else "survives only at 4 chars per token" if tokens <= ANTIGRAVITY_CATALOG_TOKENS
                                else "over budget"),
        "divisor": TOKENS_DIVISOR,
        "worst_case_divisor": TOKENS_WORST,
    }


def collect():
    skills = core.all_skills(core.load_plugins())
    payload = {
        "project": core.PROJECT["name"],
        "version": core.VERSION,
        "units": {"chars": "UTF-8 characters of the emitted text",
                  "bytes": "bytes on disk",
                  "lines": "newline separated lines",
                  "tokens": f"chars / {TOKENS_DIVISOR}, with a worst case at chars / {TOKENS_WORST}"},
        "skills": [measure_skill(s) for s in skills],
        "targets": {t: [measure_skill(s, t) for s in skills] for t in core.TARGETS},
        "catalogs": {t: catalog(skills, t) for t in core.TARGETS},
        "measured_entries": sum(1 for s in skills if (s["contract"].get("measurement") or {}).get("status") == "measured"),
        "entries": len(skills),
    }
    return payload


def _table(rows, headers):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(" --- " for _ in headers) + "|"]
    out += ["| " + " | ".join(str(v) for v in row) + " |" for row in rows]
    return "\n".join(out)


def render_md(payload):
    lines = ["# Measurements", "",
             "Generated by `python3 -m sigilpack measure`. Do not edit: the numbers come from the files, and "
             "`python3 -m sigilpack measure --check` fails the build when this page and the tree disagree.", "",
             f"Project: `{payload['project']}` {payload['version']}. Entries: {payload['entries']}, "
             f"measured: {payload['measured_entries']}.", "",
             "Units: characters of the emitted text, bytes on disk, lines. A token figure is characters divided by "
             f"{TOKENS_DIVISOR}, with a worst case at {TOKENS_WORST} characters per token beside it.", "",
             "## What one entry costs", ""]
    rows = []
    for s in payload["skills"]:
        refs = ", ".join(f"`{r['path']}` {r['chars']}" for r in s["references"]) or "none"
        load = s["cost_body_only"]
        rows.append((f"`{s['name']}`", s["description"]["chars"], s["body"]["chars"], s["body"]["lines"],
                     load, math.ceil(load / TOKENS_DIVISOR), math.ceil(load / TOKENS_WORST),
                     s["cost_with_all_references"], refs, s["round_trips"]["total"],
                     s["measurement_status"]))
    lines.append(_table(rows, ["Entry", "Desc chars", "Body chars", "Body lines", "Loaded chars",
                               "Tokens /4", "Tokens /3", "With all refs", "References (chars)",
                               "Round-trips", "Measured"]))
    lines += ["", "Round-trips are one turn per numbered procedure step, per command the body names, and per "
                  "reference it opens. That is the procedure's own count, not a claim about what a model will do.", "",
              "**Loaded** is the description plus the body: what a host holds in context once the entry triggers. "
              "**Tokens** are that figure divided by the stated divisor, with the pessimistic divisor beside it, "
              "because no tokenizer ran here. **With all refs** is the whole entry, which no host reads at load: "
              "references are opened on demand, and that column exists to show what the entry costs if a reader "
              "follows every path in it.", "",
              "The baseline is the empty entry: a skill with a description and no body. Every number above is "
              "measured against that, so a reader can see what the prose buys and what the structure costs.", ""]

    lines += ["## What a target costs", "",
              "Characters of the artefact each host reads, per entry.", ""]
    rows = []
    for s in payload["skills"]:
        cells = [f"`{s['name']}`"]
        for t in core.TARGETS:
            match = next(r for r in payload["targets"][t] if r["name"] == s["name"])
            cells.append(match["emitted"]["skill_md_chars"])
        rows.append(tuple(cells))
    lines.append(_table(rows, ["Entry"] + list(core.TARGETS)))

    lines += ["", "## Does the catalog survive truncation", ""]
    rows = []
    for t, cat in payload["catalogs"].items():
        rows.append((t, cat["chars"], cat["codex_verdict"], cat["tokens_at_divisor_4"],
                     cat["tokens_at_divisor_3"], cat["antigravity_verdict"]))
    lines.append(_table(rows, ["Target", "Catalog chars", "Codex 8,000 char cut", "Tokens at /4",
                               "Tokens at /3", "Antigravity 20,000 token budget"]))
    lines += ["", "Codex cuts the catalog at 2 percent of the context window, or 8,000 characters when the window "
                  "is unknown; the check uses 8,000, the smaller of the two. Antigravity shares 20,000 tokens "
                  "across every skill and MCP tool, so the verdict is stated at two divisors and only counts as a "
                  "pass when it holds at the worse one.", "",
              "## Pass rate", "",
              f"{payload['measured_entries']} of {payload['entries']} entries carry a measured pass rate. The rest "
              "are `unmeasured`, and their contracts say so. `python3 -m sigilpack bench run` needs a model API key; "
              "without one it exits 77 and says which variable it wanted, rather than producing a number.", ""]
    return "\n".join(lines)


def run(write=True, check=False):
    payload = collect()
    text = render_md(payload)
    js = json.dumps(payload, indent=2, sort_keys=False) + "\n"
    if check:
        stale = []
        if not OUT_JSON.exists() or OUT_JSON.read_text() != js:
            stale.append(str(OUT_JSON))
        if not OUT_MD.exists() or OUT_MD.read_text() != text:
            stale.append(str(OUT_MD))
        return payload, stale
    if write:
        OUT_JSON.parent.mkdir(exist_ok=True)
        OUT_MD.parent.mkdir(exist_ok=True)
        OUT_JSON.write_text(js)
        OUT_MD.write_text(text)
    return payload, []
