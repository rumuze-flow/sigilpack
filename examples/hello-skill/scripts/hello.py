#!/usr/bin/env python3
"""Write one greeting file. Exit 2 on a bad path, never a traceback."""
import argparse
import sys
from pathlib import Path


def main(argv):
    parser = argparse.ArgumentParser(description="write a greeting")
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv[1:])
    try:
        Path(args.out).write_text("hello\n", encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot write {args.out}: {exc.strerror or exc}", file=sys.stderr)
        return 2
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
