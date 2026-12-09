#!/usr/bin/env python3
"""Check a threat model for gaps: assets without threats, threats without a response."""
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




CATEGORIES = ("spoofing", "tampering", "repudiation", "information-disclosure",
              "denial-of-service", "elevation-of-privilege")
STATUSES = ("open", "mitigated", "accepted", "transferred")


def check(model):
    problems = []
    assets = [a.get("name") for a in model.get("assets") or [] if a.get("name")]
    if not assets:
        problems.append("no assets listed")
    if not model.get("boundaries"):
        problems.append("no trust boundaries listed")
    covered = set()
    for i, threat in enumerate(model.get("threats") or []):
        label = threat.get("id") or f"threat {i + 1}"
        if not str(threat.get("description", "")).strip():
            problems.append(f"{label}: description is empty")
        if threat.get("asset") not in assets:
            problems.append(f"{label}: asset {threat.get('asset')!r} is not in the asset list")
        else:
            covered.add(threat["asset"])
        if threat.get("category") not in CATEGORIES:
            problems.append(f"{label}: category must be one of {', '.join(CATEGORIES)}")
        status = threat.get("status")
        if status not in STATUSES:
            problems.append(f"{label}: status must be open, mitigated, accepted or transferred")
        elif status != "open" and len(str(threat.get("response", "")).strip()) < 10:
            problems.append(f"{label}: status {status} needs a response of 10 characters or more")
        if status == "open" and not str(threat.get("next_action", "")).strip():
            problems.append(f"{label}: an open threat needs a next_action")
    for asset in sorted(set(assets) - covered):
        problems.append(f"asset {asset!r} carries no threat, so nobody has thought about how it fails")
    for boundary in model.get("boundaries") or []:
        for key in ("name", "crosses"):
            if not boundary.get(key):
                problems.append(f"boundary {boundary.get('name')!r} is missing {key}")
    return problems


def summary(model):
    threats = model.get("threats") or []
    open_count = sum(1 for t in threats if t.get("status") == "open")
    rows = [("assets", len(model.get("assets") or [])),
            ("trust boundaries", len(model.get("boundaries") or [])),
            ("threats", len(threats)),
            ("open", open_count)]
    return rows


SAMPLE_OK = {
    "system": "billing webhook receiver",
    "assets": [{"name": "card token", "data": "token", "owner": "payments"}],
    "boundaries": [{"name": "internet to dmz", "crosses": "provider to our edge"}],
    "threats": [{"id": "T1", "asset": "card token", "category": "information-disclosure",
                 "description": "token leaks through verbose error pages",
                 "status": "mitigated",
                 "response": "generic error page, token redacted in logs"}],
}

SAMPLE_BAD = {
    "assets": [{"name": "ledger"}],
    "threats": [{"id": "T1", "asset": "vault", "category": "badness",
                 "description": "", "status": "open"}],
}


def selftest():
    assert check(SAMPLE_OK) == [], check(SAMPLE_OK)
    bad = check(SAMPLE_BAD)
    for expected in ("no trust boundaries", "not in the asset list", "category must be",
                     "description is empty", "needs a next_action"):
        assert any(expected in p for p in bad), (expected, bad)
    print("selftest ok")


def main(argv):
    if "--selftest" in argv:
        selftest()
        return 0
    if len(argv) < 2:
        print("usage: model_check.py <model.json> | --selftest", file=sys.stderr)
        return 2
    model = load_json(argv[1])
    for label, value in summary(model):
        print(f"{label:18} {value}")
    problems = check(model)
    for problem in problems:
        print("gap:", problem)
    print(f"\n{len(problems)} gaps")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
