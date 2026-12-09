"""Install the entries into a host's skill directory, and report what this machine can run.

The install path per host comes from the load path documented in docs/targets.md,
not from a guess. Where a host has no documented user-scope path, this module says
so and asks for --dir instead of inventing one.
"""
import importlib.util
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import core, validate

MANIFEST = ".sigilpack-install.json"

HOSTS = {
    "claude-code": {
        "project": ".claude/skills",
        "user": ".claude/skills",
        "markers": (".claude", "CLAUDE.md"),
        "doc": "https://code.claude.com/docs/en/skills",
    },
    "codex": {
        "project": ".agents/skills",
        "user": ".agents/skills",
        "markers": (".agents", "AGENTS.md"),
        "doc": "https://learn.chatgpt.com/docs/build-skills",
    },
    "gemini-cli": {
        "project": ".agents/skills",
        "user": ".agents/skills",
        "markers": (".gemini", "GEMINI.md"),
        "doc": None,
    },
    "antigravity": {
        "project": "skills",
        "user": None,
        "markers": (".antigravity",),
        "doc": "https://antigravity.google/docs/skills/",
    },
    "agents": {
        "project": ".agents/skills",
        "user": ".agents/skills",
        "markers": ("AGENTS.md",),
        "doc": None,
    },
}


class Usage(Exception):
    """A caller mistake: exit 2 with one line, never a traceback."""


# ---------------------------------------------------------------- probing

def module_name(spec):
    """'pypdf>=4.0' -> 'pypdf'; 'ruamel.yaml' -> 'ruamel'."""
    name = str(spec)
    for sep in (">=", "<=", "==", "!=", "~=", ">", "<", "[", " ", ";"):
        name = name.split(sep)[0]
    return name.strip().lower().replace("-", "_")


def binary_name(entry):
    """'poppler-utils (pdftoppm), OCR path only' -> 'pdftoppm'."""
    text = str(entry).strip()
    if "(" in text and ")" in text:
        return text[text.index("(") + 1:text.index(")")].split(",")[0].strip()
    return text.split(",")[0].split(" ")[0].strip()


def probe_runtime(contract):
    """What this machine is missing for this entry.

    (packages, binaries, optional). The first two make the entry unrunnable
    here. The third is a list of names the entry declares under
    runtime.optional: it runs without them in a reduced form, so they never
    stop an install and never fail doctor.
    """
    rt = contract.get("runtime") or {}
    missing_packages = [p for p in rt.get("packages") or []
                        if importlib.util.find_spec(module_name(p)) is None]
    missing_binaries = []
    for entry in rt.get("system") or []:
        binary = binary_name(entry)
        if binary and shutil.which(binary) is None:
            missing_binaries.append(binary)
    optional = rt.get("optional") or {}
    missing_optional = []
    for spec in optional.get("packages") or []:
        if importlib.util.find_spec(module_name(spec)) is None:
            missing_optional.append(module_name(spec))
    for entry in optional.get("system") or []:
        binary = binary_name(entry)
        if binary and shutil.which(binary) is None:
            missing_optional.append(binary)
    return missing_packages, missing_binaries, missing_optional


def reduced_note(name, missing):
    return (f"note  {name}: installed without {', '.join(missing)}; "
            "the entry runs in a reduced form until that is installed")


def reason(contract, missing_packages, missing_binaries):
    bits = []
    if missing_packages:
        bits.append("missing package " + ", ".join(missing_packages))
    if missing_binaries:
        bits.append("missing binary " + ", ".join(missing_binaries))
    return "; ".join(bits)


def install_hint(packages):
    if not packages:
        return ""
    names = [module_name(p) for p in packages]
    return "pip install " + " ".join(names)


# ---------------------------------------------------------------- placement

def detect(cwd, home):
    """Hosts whose markers exist here. More than one means the caller names the host."""
    found = []
    for host, spec in HOSTS.items():
        for marker in spec["markers"]:
            if (cwd / marker).exists() or (home / marker).exists():
                found.append(host)
                break
    return found


def resolve(target, scope, directory, cwd, home):
    if target not in HOSTS:
        raise Usage(f"unknown target {target!r}; choose from {', '.join(HOSTS)}")
    if directory:
        return Path(directory).expanduser().resolve()
    relative = HOSTS[target].get(scope)
    if not relative:
        raise Usage(f"{target} has no documented {scope} install path; pass --dir to name one")
    return ((cwd if scope == "project" else home) / relative).resolve()


def select_entries(skills, names):
    if not names:
        return skills
    wanted = {n.strip() for n in names if n.strip()}
    by_name = {s["contract"]["name"]: s for s in skills}
    unknown = sorted(wanted - set(by_name))
    if unknown:
        raise Usage(f"no entry named {', '.join(unknown)}; run sigilpack list")
    return [by_name[n] for n in wanted]


def plan(skills, target, include_all=False):
    """(install, skipped, files, reduced).

    files maps a path relative to the destination. reduced lists the entries
    that install without an optional dependency they declare.
    """
    install, skipped, files, reduced = [], [], {}, []
    prefix = core.SKILL_DIR[target] + "/"
    for skill in skills:
        name = skill["contract"]["name"]
        if target not in (skill["contract"].get("targets") or []):
            skipped.append((name, f"not emitted for {target}"))
            continue
        packages, binaries, optional = probe_runtime(skill["contract"])
        if (packages or binaries) and not include_all:
            hint = install_hint(packages)
            why = reason(skill["contract"], packages, binaries)
            skipped.append((name, why + (f"; {hint}" if hint else "")))
            continue
        if optional:
            reduced.append((name, optional))
        for rel, content in core.skill_files(skill, target).items():
            key = rel[len(prefix):] if rel.startswith(prefix) else rel
            files[key] = content
        install.append(name)
    return install, skipped, files, reduced


def read_manifest(dest):
    path = dest / MANIFEST
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        raise Usage(f"{path} is not valid JSON; refusing to guess what was installed")


def collisions(dest, install, manifest):
    """Entry directories that exist here and were not written by this tool."""
    known = set((manifest or {}).get("entries") or {})
    return [name for name in install if (dest / name).exists() and name not in known]


def write_files(dest, files):
    written = []
    for rel, content in sorted(files.items()):
        path = dest / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        data = content if isinstance(content, bytes) else content.encode("utf-8")
        path.write_bytes(data)
        written.append(path)
    return written


def write_manifest(dest, target, scope, entries):
    manifest = {
        "tool": core.PROJECT["name"],
        "version": core.VERSION,
        "target": target,
        "scope": scope,
        "installed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "entries": entries,
    }
    (dest / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


# ---------------------------------------------------------------- commands

def cmd_install(args, skills, cwd, home):
    if args.target:
        targets = [args.target]
    else:
        found = detect(cwd, home)
        if not found:
            raise Usage("no host found here. Name one with --target: " + ", ".join(HOSTS))
        if len(found) > 1:
            raise Usage("more than one host matches this directory (" + ", ".join(found) +
                        "); name one with --target")
        targets = found
    target = targets[0]
    dest = resolve(target, args.scope, args.dir, cwd, home)

    selected = select_entries(skills, args.entry)
    install, skipped, files, reduced = plan(selected, target, include_all=args.all)
    manifest = read_manifest(dest)
    taken = collisions(dest, install, manifest)

    for name, why in skipped:
        print(f"skip  {name}: {why}")
    if taken and not args.force:
        raise Usage(f"{dest} already holds {', '.join(taken)} and this tool did not put them there. "
                    "Move them, or pass --force to overwrite")
    if not install:
        print(f"nothing to install for {target}: every selected entry is missing something here. "
              "Run sigilpack doctor for the list, or --all to install them anyway.")
        return 1

    if args.dry_run:
        print(f"would install {len(install)} entries into {dest} ({target}, {args.scope})")
        for rel in sorted(files):
            print(f"  write {dest / rel}")
        print(f"  write {dest / MANIFEST}")
        for name, missing in reduced:
            print(reduced_note(name, missing))
        print("no files written: this was a dry run")
        return 0

    written = write_files(dest, files)
    entries = {}
    for rel in files:
        entries.setdefault(rel.split("/")[0], []).append(rel)
    merged = dict((manifest or {}).get("entries") or {})
    merged.update(entries)
    write_manifest(dest, target, args.scope, merged)
    print(f"installed {len(install)} entries into {dest} ({target}, {args.scope})")
    for name in install:
        print(f"  {name}")
    print(f"{len(written)} files written, manifest at {dest / MANIFEST}")
    for name, missing in reduced:
        print(reduced_note(name, missing))
    print("sigilpack did not touch host settings, AGENTS.md, CLAUDE.md or any file outside that directory")
    return 0


def cmd_uninstall(args, skills, cwd, home):
    target = args.target
    if not target:
        found = detect(cwd, home)
        if len(found) != 1:
            raise Usage("name the host with --target: " + ", ".join(HOSTS))
        target = found[0]
    dest = resolve(target, args.scope, args.dir, cwd, home)
    manifest = read_manifest(dest)
    if not manifest:
        raise Usage(f"no {MANIFEST} in {dest}: this tool did not install anything there")
    entries = manifest.get("entries") or {}
    names = list(entries) if not args.entry else [n for n in args.entry if n in entries]
    missing = [n for n in (args.entry or []) if n not in entries]
    if missing:
        raise Usage(f"{dest} has no record of {', '.join(missing)}")
    if not names:
        raise Usage(f"{dest} has no entries recorded")

    victims = [dest / rel for name in names for rel in entries[name]]
    if args.dry_run:
        print(f"would remove {len(names)} entries from {dest}")
        for path in sorted(victims):
            print(f"  remove {path}")
        if set(names) == set(entries):
            print(f"  remove {dest / MANIFEST}")
        print("no files removed: this was a dry run")
        return 0

    removed = 0
    for path in victims:
        if path.is_file():
            path.unlink()
            removed += 1
    for name in names:
        folder = dest / name
        for child in sorted(folder.rglob("*"), reverse=True):
            if child.is_dir() and not any(child.iterdir()):
                child.rmdir()
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()
    remaining = {k: v for k, v in entries.items() if k not in names}
    if remaining:
        write_manifest(dest, manifest.get("target", target), manifest.get("scope", args.scope), remaining)
    else:
        (dest / MANIFEST).unlink()
    print(f"removed {len(names)} entries from {dest}: {removed} files")
    return 0


def cmd_doctor(args, skills, cwd, home):
    found = detect(cwd, home)
    print(f"python           {sys.version.split()[0]}  ({sys.executable})")
    print(f"sigilpack        {core.VERSION}  (tree: {core.ROOT})")
    print(f"host detected    {', '.join(found) if found else 'none'}")
    if args.target:
        targets = [args.target]
    elif len(found) == 1:
        targets = found
    else:
        targets = []
    for target in targets:
        for scope in ("project", "user"):
            try:
                dest = resolve(target, scope, None, cwd, home)
            except Usage as exc:
                print(f"install path     {target} {scope}: {exc}")
                continue
            print(f"install path     {target} {scope}: {dest}")

    problems = 0
    print("")
    print(f"{'entry':26} {'runs here':10} notes")
    for skill in skills:
        contract = skill["contract"]
        name = contract["name"]
        packages, binaries, optional = probe_runtime(contract)
        if packages or binaries:
            problems += 1
            note = reason(contract, packages, binaries)
            hint = install_hint(packages)
            if hint:
                note += f"; {hint}"
        elif optional:
            note = ("missing optional " + ", ".join(optional) +
                    "; runs in a reduced form, and install does not skip it")
        else:
            rt = contract.get("runtime") or {}
            note = ("declared requirements present" if (rt.get("packages") or rt.get("system"))
                    else "no third-party requirement")
        print(f"{name:26} {'yes' if not (packages or binaries) else 'no':10} {note}")

    for target in targets:
        try:
            dest = resolve(target, "project", None, cwd, home)
        except Usage:
            continue
        manifest = read_manifest(dest)
        if not manifest:
            continue
        installed = sorted((manifest.get("entries") or {}))
        broken, reduced = [], []
        for name in installed:
            match = next((s for s in skills if s["contract"]["name"] == name), None)
            if not match:
                continue
            packages, binaries, optional = probe_runtime(match["contract"])
            if packages or binaries:
                broken.append(f"{name} ({reason(match['contract'], packages, binaries)})")
            elif optional:
                reduced.append(f"{name} ({', '.join(optional)})")
        print("")
        print(f"installed in {dest}: {len(installed)} entries")
        if broken:
            print("  cannot run here now: " + "; ".join(broken))
        else:
            print("  every installed entry can run here")
        if reduced:
            print("  reduced here now, missing an optional dependency: " + "; ".join(reduced))

    print("")
    print("what sigilpack will touch: only <install path>/<entry>/ and the manifest beside it")
    print("what it will not touch: host settings, AGENTS.md, CLAUDE.md, plugin manifests, anything else")

    contradictions = validate.Report()
    for skill in skills:
        validate.check_body_contract(skill, contradictions)
    if contradictions.failures:
        print("")
        print("entries whose body contradicts their own contract:")
        for (scope, name), row in sorted(contradictions.rows.items()):
            for msg in row["fail"]:
                print(f"  {scope} {name}: {msg}")

    if problems:
        print(f"\n{problems} of {len(skills)} entries cannot run on this machine as things stand")
    if contradictions.failures:
        print(f"\n{contradictions.failures} body line(s) instruct what the contract does not declare")
    if problems or contradictions.failures:
        return 1
    print(f"\nevery one of the {len(skills)} entries can run here, and none of them contradicts its contract")
    return 0
