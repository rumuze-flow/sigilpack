# Changelog entry

Use when a change needs one line in `CHANGELOG.md` and the section is obvious. Do not use it to decide the version, and do not use it to write release notes for a reader who was not there.

1. Pick the section from the change, not from the commit prefix: Added, Changed, Deprecated, Removed, Fixed, Security.
2. Run `python3 scripts/changelog_line.py --kind fixed --text "the sentence a user would say"`.
3. Paste the line under the section in the `Unreleased` block.

Exit: the line is in `CHANGELOG.md` under the right heading, and it describes what changed for a user rather than what the diff touched. If the command exits 2, the kind is not one of the six; pick a real one.
