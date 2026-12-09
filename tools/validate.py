#!/usr/bin/env python3
"""Compatibility shim: use `sigilpack validate` instead."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sigilpack.cli import main

if __name__ == "__main__":
    sys.exit(main(["validate", *sys.argv[1:]]))
