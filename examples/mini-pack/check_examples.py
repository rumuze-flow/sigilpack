#!/usr/bin/env python3
"""The example pack's own check: run each skill's script the way its body says.

Exit 0 when both skills behave, 1 when one does not, 2 on a usage error.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHANGELOG = HERE / "skills" / "changelog-entry" / "scripts" / "changelog_line.py"
README = HERE / "skills" / "readme-check" / "scripts" / "readme_check.py"


def run(script, *args):
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True)


def check_changelog():
    proc = run(CHANGELOG, "--kind", "fixed", "--text", "stop the crash")
    if proc.returncode != 0 or proc.stdout.strip() != "- Fixed: stop the crash":
        print("FAIL changelog-entry: " + (proc.stderr or proc.stdout).strip())
        return 1
    proc = run(CHANGELOG, "--kind", "nonsense", "--text", "x")
    if proc.returncode != 2 or "Traceback" in proc.stderr:
        print("FAIL changelog-entry: an unknown section must exit 2 with one line")
        return 1
    print("PASS changelog-entry")
    return 0


def check_readme():
    with tempfile.TemporaryDirectory() as tmp:
        good = Path(tmp) / "README.md"
        good.write_text("# x\n\n## What it is\n\n## Install\n\n## Usage\n\n## License\n", encoding="utf-8")
        proc = run(README, good)
        if proc.returncode != 0 or "README ok" not in proc.stdout:
            print("FAIL readme-check: a complete README must pass: " + (proc.stderr or proc.stdout).strip())
            return 1
        thin = Path(tmp) / "thin.md"
        thin.write_text("# x\n", encoding="utf-8")
        proc = run(README, thin)
        if proc.returncode != 1 or "missing sections" not in proc.stdout:
            print("FAIL readme-check: a thin README must exit 1 with the missing list")
            return 1
        proc = run(README, Path(tmp) / "nothing.md")
        if proc.returncode != 2 or "Traceback" in proc.stderr:
            print("FAIL readme-check: a missing file must exit 2 with one line")
            return 1
    print("PASS readme-check")
    return 0


def main(argv):
    wanted = argv[1:]
    checks = {"changelog-entry": check_changelog, "readme-check": check_readme}
    if wanted:
        unknown = [name for name in wanted if name not in checks]
        if unknown:
            print(f"error: no example skill named {', '.join(unknown)}", file=sys.stderr)
            return 2
    else:
        wanted = list(checks)
    failures = sum(checks[name]() for name in wanted)
    if failures:
        print(f"{failures} example check(s) failed")
        return 1
    print(f"{len(wanted)} example check(s) passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
