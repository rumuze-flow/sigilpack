#!/usr/bin/env python3
"""Diff two component inventories: added, removed, and version changes."""
import json
import sys
from pathlib import Path

def load_json(path):
    """A missing or malformed file is a one line error with exit 2, never a traceback."""
    target = Path(path)
    if not target.exists():
        print(f"error: no file at {path}", file=sys.stderr)
        raise SystemExit(2)
    try:
        return json.loads(target.read_text(encoding="utf-8"))
    except OSError as exc:
        print(f"error: cannot read {path}: {exc.strerror or exc}", file=sys.stderr)
        raise SystemExit(2)
    except json.JSONDecodeError as exc:
        print(f"error: {path} is not valid JSON: {exc}", file=sys.stderr)
        raise SystemExit(2)



def components(data):
    items = data.get("components") if isinstance(data, dict) else data
    if not isinstance(items, list):
        print('error: expected a list of components or {"components": [...]}', file=sys.stderr)
        raise SystemExit(2)
    out = {}
    for item in items or []:
        name = item.get("name") or item.get("package")
        if not name:
            continue
        out[name] = str(item.get("version", ""))
    return out


def load(path):
    return components(load_json(path))


def diff(before, after):
    added = sorted(set(after) - set(before))
    removed = sorted(set(before) - set(after))
    changed = sorted(n for n in set(before) & set(after) if before[n] != after[n])
    return added, removed, [(n, before[n], after[n]) for n in changed]


def selftest():
    before = {"components": [{"name": "left-pad", "version": "1.0.0"},
                             {"name": "axios", "version": "1.6.0"}]}
    after = {"components": [{"name": "axios", "version": "1.7.2"},
                            {"name": "lodash", "version": "4.17.21"}]}
    added, removed, changed = diff(components(before), components(after))
    assert added == ["lodash"], added
    assert removed == ["left-pad"], removed
    assert changed == [("axios", "1.6.0", "1.7.2")], changed
    print("selftest ok")


def main(argv):
    if "--selftest" in argv:
        selftest()
        return 0
    if len(argv) < 3:
        print("usage: sbom_diff.py before.json after.json | --selftest", file=sys.stderr)
        return 2
    added, removed, changed = diff(load(argv[1]), load(argv[2]))
    for name in added:
        print(f"added    {name}")
    for name in removed:
        print(f"removed  {name}")
    for name, old, new in changed:
        print(f"changed  {name} {old} -> {new}")
    print(f"\n{len(added)} added, {len(removed)} removed, {len(changed)} changed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
