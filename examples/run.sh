#!/usr/bin/env bash
# Run both examples end to end against a scratch copy of the tree.
#
#   bash examples/run.sh
#
# It copies the repository to a temporary directory, adds the example skill and the
# example pack, validates the result, installs it into a scratch host, runs what it
# installed, and removes the scratch copy on exit. Nothing in the repository changes.
set -euo pipefail

repo=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

cp -R "$repo/." "$work/"
rm -rf "$work/.git" "$work/dist" "$work/build"
find "$work" -name "__pycache__" -type d -prune -exec rm -rf {} + 2>/dev/null || true
find "$work" -name "*.egg-info" -type d -prune -exec rm -rf {} + 2>/dev/null || true

cp -R "$repo/examples/hello-skill" "$work/skills/hello-skill"
cp -R "$repo/examples/mini-pack" "$work/plugins/mini-pack"

python3 - "$work" <<'PY'
import json
import sys
from pathlib import Path

path = Path(sys.argv[1]) / "bench" / "tasks.json"
data = json.loads(path.read_text(encoding="utf-8"))
data["tasks"] += [
    {
        "id": "hello-skill-write",
        "skill": "hello-skill",
        "prompt": "Write the greeting file the hello-skill entry describes and read it back.",
        "required_sections": [],
        "checks": [
            {"type": "contains", "value": "hello", "name": "mentions the greeting"},
            {"type": "min_lines", "value": 2, "name": "at least two lines"},
        ],
    },
    {
        "id": "changelog-entry-line",
        "skill": "changelog-entry",
        "prompt": "Turn the change 'the parser stopped crashing on empty input' into a changelog line.",
        "required_sections": [],
        "checks": [
            {"type": "regex", "value": "(?i)fixed", "name": "names the section"},
            {"type": "min_lines", "value": 2, "name": "at least two lines"},
        ],
    },
    {
        "id": "readme-check-run",
        "skill": "readme-check",
        "prompt": "Check this repository's README for the sections a stranger needs and report what is missing.",
        "required_sections": [],
        "checks": [
            {"type": "regex", "value": "(?i)readme|sections", "name": "talks about the README"},
            {"type": "min_lines", "value": 2, "name": "at least two lines"},
        ],
    },
]
path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
PY

cd "$work"
python3 tools/build_tree.py

echo "== validate the scratch tree"
log=$(mktemp)
if ! python3 -m sigilpack validate --target claude-code > "$log" 2>&1; then
  grep -E "fail:|checks," "$log" | head -20
  echo "the scratch tree did not validate" >&2
  exit 1
fi
tail -1 "$log"

echo
echo "== the example pack's own check"
python3 "$work/plugins/mini-pack/check_examples.py"

echo
echo "== install the entries into a scratch host"
python3 -m sigilpack install --target claude-code --dir "$work/host" --entry hello-skill --entry changelog-entry --entry readme-check

echo
echo "== run what was installed"
python3 "$work/host/hello-skill/scripts/hello.py" --out "$work/greeting.txt"
cat "$work/greeting.txt"
python3 "$work/host/changelog-entry/scripts/changelog_line.py" --kind fixed --text "the example runs end to end"
python3 "$work/host/readme-check/scripts/readme_check.py" "$repo/README.md"

echo
echo "== uninstall"
python3 -m sigilpack uninstall --target claude-code --dir "$work/host"

echo
echo "== done: the example skill and the example pack both ran end to end"
