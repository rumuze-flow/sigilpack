"""Command line interface: sigilpack <command>."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from . import bench, core, hosts, measure, rename, runrecord, validate as validate_mod

DIST = core.ROOT / "dist"


def cmd_version(args):
    print("sigilpack " + core.VERSION)
    return 0


def _summary(skill):
    c = skill["contract"]
    return {
        "name": c["name"],
        "description": c["description"],
        "version": c.get("version"),
        "status": c.get("status"),
        "plugin": skill.get("plugin"),
        "targets": c.get("targets"),
        "permissions": c.get("permissions"),
        "runtime": c.get("runtime"),
        "check": c.get("check"),
    }


def cmd_list(args):
    plugins = core.load_plugins()
    core_skills = core.load_skills()
    if args.json:
        payload = {
            "version": core.VERSION,
            "core": [_summary(s) for s in core_skills],
            "plugins": [
                {
                    "name": p["name"],
                    "description": p["manifest"].get("description", ""),
                    "version": p["manifest"].get("version", ""),
                    "skills": [_summary(s) for s in p["skills"]],
                }
                for p in plugins
            ],
        }
        print(json.dumps(payload, indent=2))
        return 0
    print("core")
    for s in core_skills:
        print(f"  {s['name']:24} {s['contract']['description'][:70]}")
    for p in plugins:
        print(f"\nplugin {p['name']}  ({len(p['skills'])} skills)")
        print(f"  {p['manifest'].get('description', '')}")
        for s in p["skills"]:
            print(f"  - {s['name']:22} {s['contract']['description'][:60]}")
    return 0


def cmd_show(args):
    for s in core.all_skills(core.load_plugins()):
        if s["name"] == args.name:
            print(json.dumps(_summary(s), indent=2))
            return 0
    for p in core.load_plugins():
        if p["name"] == args.name:
            print(json.dumps({"name": p["name"], "manifest": p["manifest"],
                              "skills": [s["name"] for s in p["skills"]]}, indent=2))
            return 0
    print(f"no skill or plugin named {args.name}", file=sys.stderr)
    return 1


def cmd_validate(args):
    core.require_checkout("validate")
    targets = None
    if args.target and args.target != "all":
        targets = [args.target]
    try:
        report = validate_mod.run(targets=targets, strict=args.strict, plugin=args.plugin)
    except core.SourceError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.budget:
        total, rows = core.listing_cost(core.all_skills(core.load_plugins()))
        print(f"{'skill':26} {'plugin':18} {'desc':>5} {'listing':>8} {'body B':>7} {'lines':>6}")
        for r in rows:
            print(f"{r['name']:26} {str(r['plugin'] or '-'):18} {r['description']:5} "
                  f"{r['listing']:8} {r['body_bytes']:7} {r['body_lines']:6}")
        print(f"{'total listing':26} {'':18} {'':5} {total:8} "
              f"{'':7} {'':6} budget {core.CEILINGS['listing_chars']}\n")
    if args.json:
        print(json.dumps(report.as_dict(), indent=2))
    else:
        report.print()
    return 1 if report.failures else 0


def cmd_emit(args):
    core.require_checkout("emit")
    skills = core.load_skills()
    plugins = core.load_plugins()
    targets = core.TARGETS if args.target == "all" else (args.target,)
    out = Path(args.out).resolve() if args.out else DIST
    total, stale = 0, []
    for target in targets:
        files = core.build(target, skills, plugins)
        if args.check:
            for rel, content in files.items():
                path = out / target / rel
                data = content if isinstance(content, bytes) else content.encode("utf-8")
                if not path.exists() or path.read_bytes() != data:
                    stale.append(f"{target}/{rel}")
            continue
        written = core.write(target, files, out)
        total += len(written)
        if not args.quiet:
            print(f"{target}: {len(written)} files")
    if args.check:
        if stale:
            print("dist is stale:", file=sys.stderr)
            for item in stale:
                print("  " + item, file=sys.stderr)
            print("run: sigilpack emit", file=sys.stderr)
            return 1
        if not args.quiet:
            print("dist matches source")
        return 0
    if not args.quiet:
        print(f"{total} files written to {out}")
    return 0


def cmd_check(args):
    core.require_checkout("check")
    results = runrecord.run(args.paths)
    failed = 0
    for path, problems in results:
        if problems:
            failed += 1
            print(f"FAIL {path}")
            for problem in problems:
                print(f"     {problem}")
        else:
            print(f"ok   {path}")
    print(f"\n{len(results)} records, {failed} failed")
    return 1 if failed else 0


def _run_check(command, cwd):
    try:
        proc = subprocess.run(command, shell=True, cwd=str(cwd),
                              capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return 1, "timed out"
    tail = (proc.stdout or "").strip().splitlines()
    return proc.returncode, (tail[-1] if tail else (proc.stderr or "").strip()[-200:])


def cmd_test(args):
    plugins = core.load_plugins()
    rows = [("repo", "entry-failures", *_run_check(f"{sys.executable} -m unittest discover -s tests -q",
                                                  core.ROOT))]
    for skill in core.load_skills():
        code, last = _run_check(skill["contract"]["check"], skill["dir"])
        rows.append(("core", skill["name"], code, last))
    for p in plugins:
        code, last = _run_check(p["manifest"]["check"], p["dir"])
        rows.append(("plugin", p["name"], code, last))
        for skill in p["skills"]:
            code, last = _run_check(skill["contract"]["check"], skill["dir"])
            rows.append((p["name"], skill["name"], code, last))
    failures = sum(1 for r in rows if r[2] not in (0, 77))
    skipped = sum(1 for r in rows if r[2] == 77)
    if args.json:
        print(json.dumps([{"scope": r[0], "name": r[1], "exit": r[2], "last": r[3]} for r in rows], indent=2))
    else:
        for scope, name, code, last in rows:
            state = "pass" if code == 0 else ("skip" if code == 77 else "FAIL")
            print(f"{state:4} {scope:12} {name:24} exit {code}  {last[:70]}")
        print(f"\n{len(rows)} checks, {failures} failed, {skipped} skipped")
    return 1 if failures else 0


def _hosts_command(args, func):
    try:
        return func(args, core.all_skills(core.load_plugins()), Path.cwd(), Path.home())
    except hosts.Usage as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def cmd_install(args):
    return _hosts_command(args, hosts.cmd_install)


def cmd_uninstall(args):
    return _hosts_command(args, hosts.cmd_uninstall)


def cmd_doctor(args):
    return _hosts_command(args, hosts.cmd_doctor)


def build_parser():
    parser = argparse.ArgumentParser(prog="sigilpack", description="Portable agent skills: emit, validate, check.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("version", help="print the version")
    p.set_defaults(func=cmd_version)

    p = sub.add_parser("list", help="list core skills and plugins")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("show", help="show one skill or plugin")
    p.add_argument("name")
    p.set_defaults(func=cmd_show)

    p = sub.add_parser("validate", help="check the source tree, the plugin layer and every target")
    p.add_argument("--target", default="all")
    p.add_argument("--plugin", default=None)
    p.add_argument("--strict", action="store_true")
    p.add_argument("--budget", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("emit", help="write dist/<target>/")
    p.add_argument("--target", default="all")
    p.add_argument("--out", default=None)
    p.add_argument("--check", action="store_true")
    p.add_argument("--quiet", action="store_true")
    p.set_defaults(func=cmd_emit)

    p = sub.add_parser("install", help="install the entries into a host's skill directory")
    p.add_argument("--target", choices=list(hosts.HOSTS), default=None,
                   help="the host; detected from the directory when omitted")
    p.add_argument("--scope", choices=["project", "user"], default="project")
    p.add_argument("--dir", default=None, help="an exact destination instead of the host's path")
    p.add_argument("--entry", action="append", default=[], help="install only these entries")
    p.add_argument("--all", action="store_true", help="install entries whose declared runtime is not met here")
    p.add_argument("--force", action="store_true", help="overwrite entry directories this tool did not create")
    p.add_argument("--dry-run", action="store_true", help="show every file and path, write nothing")
    p.set_defaults(func=cmd_install)

    p = sub.add_parser("uninstall", help="remove what install wrote, and nothing else")
    p.add_argument("--target", choices=list(hosts.HOSTS), default=None)
    p.add_argument("--scope", choices=["project", "user"], default="project")
    p.add_argument("--dir", default=None)
    p.add_argument("--entry", action="append", default=[])
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_uninstall)

    p = sub.add_parser("doctor", help="what this machine is missing, and which entries cannot run")
    p.add_argument("--target", choices=list(hosts.HOSTS), default=None)
    p.set_defaults(func=cmd_doctor)

    p = sub.add_parser("check", help="check study run records")
    p.add_argument("paths", nargs="*", default=["runs"])
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("measure", help="measure what every entry and target costs")
    p.add_argument("--check", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_measure)

    p = sub.add_parser("bench", help="pass-rate harness: fixed tasks, with and without an entry")
    bench_sub = p.add_subparsers(dest="action", required=True)
    q = bench_sub.add_parser("plan")
    q.set_defaults(func=cmd_bench)
    q = bench_sub.add_parser("run")
    q.add_argument("--provider", choices=["anthropic", "openai"], default="anthropic")
    q.add_argument("--model", default="claude-sonnet-4-5")
    q.add_argument("--mode", choices=["both", "with", "without"], default="both")
    q.add_argument("--dry-run", action="store_true")
    q.add_argument("--limit", type=int, default=None)
    q.add_argument("--out", default=None)
    q.set_defaults(func=cmd_bench)
    q = bench_sub.add_parser("record")
    q.add_argument("--results", default=None)
    q.set_defaults(func=cmd_bench)

    p = sub.add_parser("rename", help="list or move every copy of the project name")
    p.add_argument("--check", action="store_true")
    p.add_argument("--to", default=None)
    p.add_argument("--slug", default=None)
    p.add_argument("--package", default=None)
    p.add_argument("--script", default=None)
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_rename)

    p = sub.add_parser("test", help="run every skill and plugin check")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_test)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


def cmd_measure(args):
    core.require_checkout("measure")
    payload, stale = measure.run(write=not args.check, check=args.check)
    if args.json:
        print(json.dumps(payload, indent=2))
        return 1 if stale else 0
    if args.check:
        if stale:
            print("measurements are stale:", file=sys.stderr)
            for item in stale:
                print("  " + item, file=sys.stderr)
            print("run: sigilpack measure", file=sys.stderr)
            return 1
        print("measurements match the tree")
        return 0
    print(f"{'entry':24} {'desc':>5} {'body':>6} {'lines':>6} {'+refs':>7} {'turns':>6}  measured")
    for row in payload["skills"]:
        print(f"{row['name']:24} {row['description']['chars']:5} {row['body']['chars']:6} "
              f"{row['body']['lines']:6} {row['cost_with_all_references']:7} "
              f"{row['round_trips']['total']:6}  {row['measurement_status']}")
    print()
    for target, cat in payload["catalogs"].items():
        print(f"{target:14} catalog {cat['chars']:6} chars  codex: {cat['codex_verdict']:34} "
              f"antigravity: {cat['antigravity_verdict']}")
    print(f"\n{payload['measured_entries']} of {payload['entries']} entries have a measured pass rate")
    return 0


def cmd_bench(args):
    core.require_checkout("bench")
    if args.action == "plan":
        tasks, _ = bench.load_tasks()
        problems = bench.validate_tasks(tasks, core.all_skills(core.load_plugins()))
        for task in tasks:
            print(f"{task['id']:34} {task['skill']:22} "
                  f"{len(task.get('required_sections') or [])} sections, {len(task.get('checks') or [])} checks")
        print(f"\n{len(tasks)} tasks")
        for problem in problems:
            print("fail:", problem)
        return 1 if problems else 0
    if args.action == "run":
        try:
            return bench.run(args.provider, args.model, args.mode, args.dry_run, args.limit, args.out)
        except core.SourceError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    if args.action == "record":
        if not args.results:
            print("record needs --results FILE", file=sys.stderr)
            return 2
        try:
            return bench.record(args.results)
        except core.SourceError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
    return 2


def cmd_rename(args):
    core.require_checkout("rename")
    if args.check or not args.to:
        rows = rename.check()
        for row in rows:
            state = "rewritten" if row["handled"] else "left alone"
            print(f"{row['path']:44} {row['value']:14} x{row['count']:<3} {state}")
        print(f"\n{len(rows)} occurrences across {len({r['path'] for r in rows})} files")
        return 0 if args.check else 2
    changes, left = rename.apply(args.to, args.slug, args.package, args.script, args.dry_run)
    for path, what in changes:
        print(f"{'would change' if args.dry_run else 'changed'} {path}: {what}")
    for path in left:
        print(f"left for a person: {path}")
    return 0
