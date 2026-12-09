#!/usr/bin/env python3
"""Order incident events, show the gaps, and flag the quiet stretches."""
import datetime as dt
import sys
from pathlib import Path


def read_lines(path):
    """A missing or unreadable log is a one line error with exit 2, never a traceback."""
    target = Path(path)
    if not target.exists():
        print(f"error: no file at {path}", file=sys.stderr)
        raise SystemExit(2)
    try:
        return target.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        print(f"error: cannot read {path}: {exc.strerror or exc}", file=sys.stderr)
        raise SystemExit(2)


def parse(line):
    stamp, _, text = line.partition("|")
    text = text.strip()
    stamp = stamp.strip().replace("Z", "+00:00")
    return dt.datetime.fromisoformat(stamp), text


def build(lines, gap_minutes=60):
    events = []
    for number, line in enumerate(lines, 1):
        if not line.strip() or line.startswith("#"):
            continue
        try:
            events.append(parse(line))
        except ValueError:
            print(f"error: line {number} is not a timestamp|text event: {line.strip()}", file=sys.stderr)
            raise SystemExit(2)
    events.sort()
    rows, gaps = [], []
    first = events[0][0] if events else None
    previous = None
    for stamp, text in events:
        delta = int((stamp - first).total_seconds() // 60) if first else 0
        rows.append((stamp, delta, text))
        if previous is not None:
            quiet = (stamp - previous).total_seconds() / 60
            if quiet >= gap_minutes:
                gaps.append((previous, stamp, int(quiet)))
        previous = stamp
    return rows, gaps


def selftest():
    lines = [
        "2026-03-01T10:00:00Z | alert fires",
        "2026-03-01T10:04:00Z | on call acknowledges",
        "2026-03-01T12:30:00+00:00 | containment starts",
    ]
    rows, gaps = build(lines, gap_minutes=30)
    assert len(rows) == 3, rows
    assert rows[1][1] == 4, rows
    assert len(gaps) == 1 and gaps[0][2] == 146, gaps
    print("selftest ok")


def main(argv):
    if "--selftest" in argv:
        selftest()
        return 0
    if len(argv) < 2:
        print("usage: timeline.py events.log [--gap-minutes N] | --selftest", file=sys.stderr)
        return 2
    gap = 60
    if "--gap-minutes" in argv:
        gap = int(argv[argv.index("--gap-minutes") + 1])
    rows, gaps = build(read_lines(argv[1]), gap)
    print(f"{'when':26} {'+min':>6} event")
    for stamp, delta, text in rows:
        print(f"{stamp.isoformat():26} {delta:6} {text}")
    for start, end, quiet in gaps:
        print(f"\nquiet for {quiet} minutes: {start.isoformat()} to {end.isoformat()}")
    print(f"\n{len(rows)} events, {len(gaps)} quiet stretches over {gap} minutes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
