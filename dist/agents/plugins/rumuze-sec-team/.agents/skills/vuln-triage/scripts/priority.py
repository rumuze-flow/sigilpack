#!/usr/bin/env python3
"""Turn findings into a priority tier and a fix deadline."""
import datetime as dt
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




SLA_DAYS = {"P1": 7, "P2": 30, "P3": 90, "P4": 180}
SENSITIVE = ("secret", "personal", "financial", "health")


def tier(finding):
    cvss = float(finding.get("cvss") or 0)
    kev = bool(finding.get("kev"))
    epss = float(finding.get("epss") or 0)
    internet = finding.get("exposure") == "internet"
    sensitive = finding.get("data_class") in SENSITIVE

    if kev and (internet or sensitive):
        return "P1", "on the known exploited list and reachable or holding sensitive data"
    if cvss >= 9.0 and internet:
        return "P1", "critical score on an internet facing asset"
    if kev:
        return "P2", "known exploited, but not internet facing and not holding sensitive data"
    if cvss >= 7.0 and internet:
        return "P2", "high score on an internet facing asset"
    if cvss >= 7.0:
        return "P3", "high score behind the perimeter"
    if internet and epss >= 0.1:
        return "P3", "moderate score with a real chance of exploitation"
    if cvss >= 4.0:
        return "P3", "moderate score"
    return "P4", "low score and no exploitation signal"


def deadline(day, tier_name):
    return (day + dt.timedelta(days=SLA_DAYS[tier_name])).isoformat()


def selftest():
    cases = [
        ({"cvss": 7.5, "kev": True, "exposure": "internet"}, "P1"),
        ({"cvss": 9.8, "exposure": "internet"}, "P1"),
        ({"cvss": 8.1, "kev": True, "exposure": "internal"}, "P2"),
        ({"cvss": 7.2, "exposure": "internal"}, "P3"),
        ({"cvss": 3.1, "exposure": "internet"}, "P4"),
    ]
    for finding, expected in cases:
        got, why = tier(finding)
        assert got == expected, (finding, got, expected, why)
    assert deadline(dt.date(2026, 1, 1), "P1") == "2026-01-08"
    print("selftest ok")


def main(argv):
    if "--selftest" in argv:
        selftest()
        return 0
    if len(argv) < 2:
        print("usage: priority.py findings.json [--today YYYY-MM-DD] | --selftest", file=sys.stderr)
        return 2
    day = dt.date.today()
    if "--today" in argv:
        day = dt.date.fromisoformat(argv[argv.index("--today") + 1])
    findings = load_json(argv[1])
    rows = []
    for finding in findings:
        name, why = tier(finding)
        rows.append((name, finding.get("id", "?"), SLA_DAYS[name], deadline(day, name), why))
    rows.sort()
    print(f"{'tier':5} {'id':22} {'days':5} {'due':11} why")
    for name, ident, days, due, why in rows:
        print(f"{name:5} {ident:22} {days:5} {due:11} {why}")
    counts = {k: sum(1 for r in rows if r[0] == k) for k in SLA_DAYS}
    print("\n" + ", ".join(f"{k} {v}" for k, v in counts.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
