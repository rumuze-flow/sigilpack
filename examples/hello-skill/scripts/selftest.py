#!/usr/bin/env python3
"""Exit 0 when the entry's own tool works here, 77 when it cannot run."""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "greeting.txt"
        proc = subprocess.run([sys.executable, str(HERE / "hello.py"), "--out", str(out)],
                              capture_output=True, text=True)
        if proc.returncode != 0:
            print("FAIL: " + (proc.stderr or proc.stdout).strip())
            return 1
        if out.read_text(encoding="utf-8").strip() != "hello":
            print("FAIL: wrote the wrong text")
            return 1
    print("PASS: wrote and read back the greeting")
    return 0


if __name__ == "__main__":
    sys.exit(main())
