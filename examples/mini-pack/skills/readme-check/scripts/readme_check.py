#!/usr/bin/env python3
"""Check a README for the sections a stranger needs. Exit 0 ok, 1 missing, 2 bad input."""
import sys
from pathlib import Path

SECTIONS = {
    "what it is": ("what it is", "what this is", "about"),
    "install": ("install", "installation", "quickstart", "getting started"),
    "usage": ("usage", "use", "how to use", "commands"),
    "license": ("license", "licence"),
}


def main(argv):
    if len(argv) < 2:
        print("usage: readme_check.py README.md", file=sys.stderr)
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print(f"error: no file at {argv[1]}", file=sys.stderr)
        return 2
    headings = [line.lstrip("#").strip().lower()
                for line in path.read_text(encoding="utf-8", errors="replace").splitlines()
                if line.startswith("#")]
    missing = [name for name, words in SECTIONS.items()
               if not any(word in heading for heading in headings for word in words)]
    if missing:
        print("missing sections: " + ", ".join(missing))
        return 1
    print("README ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
