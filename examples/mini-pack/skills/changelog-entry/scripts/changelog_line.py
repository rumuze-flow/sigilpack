#!/usr/bin/env python3
"""Format one changelog line. Exit 2 on an unknown section, never a traceback."""
import argparse
import sys

SECTIONS = ("Added", "Changed", "Deprecated", "Removed", "Fixed", "Security")


def main(argv):
    parser = argparse.ArgumentParser(description="format a changelog line")
    parser.add_argument("--kind", required=True)
    parser.add_argument("--text", required=True)
    args = parser.parse_args(argv[1:])
    match = [s for s in SECTIONS if s.lower() == args.kind.lower()]
    if not match:
        print(f"error: {args.kind!r} is not one of {', '.join(SECTIONS)}", file=sys.stderr)
        return 2
    print(f"- {match[0]}: {args.text.strip()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
