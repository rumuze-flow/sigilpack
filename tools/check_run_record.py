#!/usr/bin/env python3
"""Compatibility shim: use `sigilpack check` instead."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sigilpack.cli import main

if __name__ == "__main__":
    sys.exit(main(["check", *sys.argv[1:]]))
