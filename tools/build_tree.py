#!/usr/bin/env python3
"""Copy the tree the package needs at runtime into sigilpack/tree/.

The package ships the entries so `pip install sigilpack` is enough on its own.
This copy is generated, committed, and checked: `sigilpack validate` fails when it
differs from the source, the same way it fails on a stale dist.
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sigilpack import core  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "sigilpack" / "tree"


def main(argv):
    check = "--check" in argv
    source = core.tree_snapshot(ROOT)
    present = core.tree_snapshot(TARGET) if TARGET.exists() else {}
    stale = sorted(set(source) - set(present)) + sorted(set(present) - set(source))
    stale += sorted(rel for rel in set(source) & set(present) if source[rel] != present[rel])
    if check:
        if stale:
            print(f"sigilpack/tree is stale: {len(stale)} files differ")
            for rel in stale[:10]:
                print(f"  {rel}")
            print("run python3 tools/build_tree.py")
            return 1
        print(f"sigilpack/tree matches the source ({len(source)} files)")
        return 0
    if TARGET.exists():
        shutil.rmtree(TARGET)
    for rel, data in source.items():
        path = TARGET / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    print(f"{len(source)} files written to {TARGET.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
