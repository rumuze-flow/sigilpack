"""A pass-rate harness: fixed tasks, with and without the entry, a stored result.

It runs one turn per task through a model API and scores the answer with
deterministic checks. It does not execute tools, so a task that needs a file
created is scored on the text the model produces. That limit is printed on every
run and written into every result file: a number from here is a text-level pass
rate, not a proof the skill works end to end.

No API key, no number. The run exits 77 and names the variable it wanted.
"""
import datetime as dt
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

from . import core

TASKS = core.ROOT / "bench" / "tasks.json"
RESULTS = core.ROOT / "bench" / "results"
PROVIDERS = {
    "anthropic": ("ANTHROPIC_API_KEY", "https://api.anthropic.com/v1/messages", "anthropic-version", "2023-06-01"),
    "openai": ("OPENAI_API_KEY", "https://api.openai.com/v1/chat/completions", None, None),
}
LIMITS = ("single turn, no tool execution, checks are text level: sections present, patterns present, minimum length. "
          "A pass rate from this harness says the entry changes what the model writes, not that the procedure runs.")


def load_tasks():
    if not TASKS.exists():
        raise core.SourceError(f"no task set at {TASKS}")
    data = json.loads(TASKS.read_text(encoding="utf-8"))
    return data["tasks"], data


def validate_tasks(tasks, skills):
    problems = []
    names = {s["name"] for s in skills}
    seen = set()
    for task in tasks:
        tid = task.get("id", "?")
        if task.get("skill") not in names:
            problems.append(f"{tid}: skill {task.get('skill')!r} is not in the library")
        if tid in seen:
            problems.append(f"{tid}: duplicate task id")
        seen.add(tid)
        for key in ("id", "skill", "prompt", "checks"):
            if not task.get(key):
                problems.append(f"{tid}: missing {key}")
        if "required_sections" not in task:
            problems.append(f"{tid}: missing required_sections")
        for check in task.get("checks") or []:
            if check.get("type") not in ("contains", "regex", "min_lines"):
                problems.append(f"{tid}: unknown check type {check.get('type')!r}")
    covered = {t.get("skill") for t in tasks}
    for name in sorted(names - covered):
        problems.append(f"{name}: no task")
    return problems


def _score(text, task):
    passed, failed = [], []
    for section in task.get("required_sections") or []:
        (passed if section.lower() in text.lower() else failed).append(f"section {section}")
    for check in task.get("checks") or []:
        kind = check["type"]
        if kind == "contains":
            ok = check["value"].lower() in text.lower()
        elif kind == "regex":
            ok = re.search(check["value"], text) is not None
        else:
            ok = len(text.splitlines()) >= int(check["value"])
        (passed if ok else failed).append(check.get("name", f"{kind} {check['value']}"))
    return passed, failed


def _ask(provider, model, system, prompt, timeout=120):
    key_var, url, header, header_value = PROVIDERS[provider]
    key = os.environ.get(key_var)
    if not key:
        raise core.SourceError(f"{key_var} is not set")
    if provider == "anthropic":
        payload = {"model": model, "max_tokens": 2000, "messages": [{"role": "user", "content": prompt}]}
        if system:
            payload["system"] = system
        headers = {"content-type": "application/json", "x-api-key": key, header: header_value}
    else:
        messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
        payload = {"model": model, "messages": messages, "max_tokens": 2000}
        headers = {"content-type": "application/json", "authorization": f"Bearer {key}"}
    request = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers, method="POST")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.loads(response.read().decode())
    meta = {"model_reported": data.get("model"), "usage": data.get("usage") or {}}
    if provider == "anthropic":
        return "".join(block.get("text", "") for block in data.get("content", [])), meta
    return data["choices"][0]["message"]["content"], meta


def run(provider, model, mode="both", dry_run=False, limit=None, out=None):
    skills = core.all_skills(core.load_plugins())
    tasks, meta = load_tasks()
    problems = validate_tasks(tasks, skills)
    if problems:
        raise core.SourceError("task set is invalid: " + "; ".join(problems[:5]))
    if not dry_run:
        key_var = PROVIDERS[provider][0]
        if not os.environ.get(key_var):
            print(f"cannot measure: {key_var} is not set.", flush=True)
            print("This harness needs a model. It will not produce a pass rate without one.", flush=True)
            print(f"Set {key_var} and run again, or run --dry-run to test the plumbing.", flush=True)
            return 77
    by_name = {s["name"]: s for s in skills}
    tasks = tasks[:limit] if limit else tasks
    modes = ["with", "without"] if mode == "both" else [mode]
    results = []
    for task in tasks:
        skill = by_name[task["skill"]]
        system_with = skill["body"].decode("utf-8")
        for m in modes:
            system = system_with if m == "with" else ""
            if dry_run:
                text = "\n".join(task.get("required_sections") or []) + "\n" + " ".join(
                    str(c.get("value", "")) for c in task.get("checks") or [])
                meta = {"model_reported": None, "usage": {}}
            else:
                text, meta = _ask(provider, model, system, task["prompt"])
            passed, failed = _score(text, task)
            # The output is the evidence. A pass rate with the transcript thrown
            # away is a number nobody can check.
            results.append({"task": task["id"], "skill": task["skill"], "mode": m,
                            "prompt": task["prompt"],
                            "passed": len(passed), "failed": len(failed),
                            "checks_passed": passed, "checks_failed": failed,
                            "chars": len(text),
                            "output": text,
                            "model_reported": meta.get("model_reported"),
                            "usage": meta.get("usage")})
        print(f"{task['id']:34} {task['skill']:22} scored", flush=True)

    summary = {}
    for skill in skills:
        rows = [r for r in results if r["skill"] == skill["name"]]
        if not rows:
            continue
        summary[skill["name"]] = {}
        for m in modes:
            picked = [r for r in rows if r["mode"] == m]
            total = sum(r["passed"] + r["failed"] for r in picked) or 1
            summary[skill["name"]][m] = round(sum(r["passed"] for r in picked) / total, 3)
    payload = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "provider": provider,
        "model": model,
        "dry_run": dry_run,
        "limits": LIMITS,
        "task_set": str(TASKS.relative_to(core.ROOT)),
        "tasks": len(tasks),
        "summary": summary,
        "results": results,
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    path = Path(out) if out else RESULTS / f"{dt.date.today().isoformat()}-{provider}-{model.replace('/', '-')}.json"
    path.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"\nwritten to {path}")
    if dry_run:
        print("dry run: these numbers came from a stub, not a model. `bench record` refuses this file.")
    for name, rates in summary.items():
        print(f"  {name:24} with {rates.get('with', '-')} without {rates.get('without', '-')}")
    return 0


def record(path):
    if not Path(path).exists():
        raise core.SourceError(f"no results file at {path}")
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if payload.get("dry_run"):
        raise core.SourceError("this result is a dry run; it measures the harness, not the entry")
    plugins = core.load_plugins()
    changed = 0
    for name, rates in (payload.get("summary") or {}).items():
        target = None
        for skill in core.all_skills(plugins):
            if skill["name"] == name:
                target = skill
        if target is None:
            print(f"skip {name}: not in the library")
            continue
        if "with" not in rates or "without" not in rates:
            print(f"skip {name}: both modes are needed")
            continue
        contract = json.loads((target["dir"] / "skill.json").read_text())
        contract["measurement"] = {
            "status": "measured",
            "method": (f"pass rate on {payload['tasks']} fixed tasks, one turn each, {payload['model']}, "
                       f"scored by deterministic checks; {payload['limits']}"),
            "with": f"{rates['with']:.2f} pass rate with the entry",
            "without": f"{rates['without']:.2f} pass rate without it",
            "date": payload["generated_at"][:10],
        }
        (target["dir"] / "skill.json").write_text(json.dumps(contract, indent=2) + "\n")
        changed += 1
    print(f"{changed} measurement blocks written")
    return 0
