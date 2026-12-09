#!/usr/bin/env python3
"""Render docs/results.md from bench/results/*.json.

The page is generated so it cannot quietly disagree with the runs on disk. With
no run on disk it says so, in as many words, and explains the one command that
would change that. A dry run is never published: it measures the harness.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "bench" / "results"
PAGE = ROOT / "docs" / "results.md"

HEADER = """# Results

What a skill actually changed, with the transcripts. Every run below came from `sigilpack bench run`,
which asks a model the same task twice: once with the entry's body as the system prompt, once with no
system prompt, then scores both against deterministic checks written in `bench/tasks.json`.

The numbers are only as good as those checks, so the page shows the checks, the raw output on both
sides, the model that answered and the tokens it cost. Read the outputs before you trust the pass rates.

"""

EMPTY = """## No run has been published yet

Nothing here is a measurement, so nothing here is a claim. The harness, the task set and the scoring
exist; what does not exist is a model to run them against, and a pass rate invented without one would be
worse than this paragraph.

To produce the first run, with a key for either provider:

```
export ANTHROPIC_API_KEY=...        # or OPENAI_API_KEY
python3 -m sigilpack bench run --provider anthropic --model <model-id>
python3 tools/build_results.py      # renders this page from bench/results/
python3 -m sigilpack bench record bench/results/<file>.json   # writes the number into each skill.json
```

A dry run (`--dry-run`) checks the plumbing and is never published here.
"""


def load():
    runs = []
    for path in sorted(RESULTS.glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("dry_run"):
            continue
        runs.append((path, payload))
    return runs


def render(runs):
    if not runs:
        return HEADER + EMPTY
    out = [HEADER]
    for path, payload in runs:
        when = str(payload.get("generated_at", ""))[:19].replace("T", " ")
        out.append(f"## {when} - {payload.get('provider')} / {payload.get('model')}\n")
        out.append(f"- run file: `bench/results/{path.name}`")
        out.append(f"- tasks: {payload.get('tasks')} from `{payload.get('task_set')}`")
        out.append(f"- scoring: {payload.get('limits')}")
        models = {r.get("model_reported") for r in payload.get("results") or [] if r.get("model_reported")}
        if models:
            out.append(f"- model reported by the provider: {', '.join(sorted(models))}")
        ins = [sum(int((r.get("usage") or {}).get(k) or 0) for k in ("input_tokens", "prompt_tokens"))
               for r in payload.get("results") or []]
        outs = [sum(int((r.get("usage") or {}).get(k) or 0) for k in ("output_tokens", "completion_tokens"))
                for r in payload.get("results") or []]
        if any(ins) or any(outs):
            out.append(f"- tokens: {sum(ins)} in, {sum(outs)} out")
        out.append("")
        out.append("| Entry | Task | With the skill | Without it |")
        out.append("| --- | --- | --- | --- |")
        seen = {}
        for row in payload.get("results") or []:
            seen.setdefault(row["task"], {})[row["mode"]] = row
        for task, modes in seen.items():
            def cell(row):
                if not row:
                    return "not run"
                return f"{row['passed']}/{row['passed'] + row['failed']} checks"
            skill = next(iter(modes.values()))["skill"]
            out.append(f"| `{skill}` | `{task}` | {cell(modes.get('with'))} | {cell(modes.get('without'))} |")
        out.append("")
        for task, modes in seen.items():
            out.append(f"### `{task}`\n")
            prompt = next(iter(modes.values())).get("prompt", "")
            out.append(f"**Prompt**\n\n```\n{prompt}\n```\n")
            for mode in ("with", "without"):
                row = modes.get(mode)
                if not row:
                    continue
                title = "With the skill" if mode == "with" else "Without the skill"
                out.append(f"**{title}** - {row['passed']} passed, {row['failed']} failed\n")
                if row.get("checks_failed"):
                    out.append(f"Failed checks: {', '.join(row['checks_failed'])}\n")
                out.append("```\n" + (row.get("output") or "").strip() + "\n```\n")
    return "\n".join(out).rstrip() + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="render docs/results.md from bench/results/")
    parser.add_argument("--check", action="store_true", help="fail when the page is stale")
    args = parser.parse_args(argv)
    text = render(load())
    if args.check:
        current = PAGE.read_text(encoding="utf-8") if PAGE.exists() else ""
        if current != text:
            print("docs/results.md is stale: run python3 tools/build_results.py", file=sys.stderr)
            return 1
        print("docs/results.md matches bench/results/")
        return 0
    PAGE.write_text(text, encoding="utf-8")
    print(f"wrote {PAGE.relative_to(ROOT)} from {len(load())} run(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
