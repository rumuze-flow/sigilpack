# Contributing

The repository is public. One maintainer pushes to `main`, and there is no pull-request flow: an outside change arrives as an issue, and the maintainer writes the commit. What follows is the bar a change has to clear, so an outside entry is held to it rather than to taste.

Two kinds of change are welcome: a fix to the tool or to an existing entry, and a new entry (a skill, or a pack of skills). Everything else is a decision, and decisions are recorded in `docs/decisions.md` before they are code.

## Before you write anything

1. Read `SPEC.md`. It is the format, and the validator enforces it, not a style guide.
2. Read `docs/cli.md` if your change touches a command, and `docs/credits.md` for why entries are shaped the way they are. It is why the entries are shaped the way they are, with the evidence behind each rule.
3. Read `docs/security.md` and `SECURITY.md`. A skill is instructions a model will follow, so a new entry is a trust decision before it is content.
4. If the entry is based on someone else's skill, run `protocols/external-skill-study.md` first and land the record in `runs/`. No study record, no entry.

`examples/` holds a working skill and a working pack that `bash examples/run.sh` runs end to end; copy one rather than starting from an empty file.

## Add a core entry

An entry is one directory under `skills/`, plus one task in `bench/tasks.json`. The validator fails an entry with no bench task, so both are part of the change.

```bash
mkdir -p skills/my-skill
# write skill.json, body.md, and references/ or scripts/ only if the entry needs them
python3 -m sigilpack validate          # names every missing key, per entry and per target
python3 -m sigilpack measure           # recompute the numbers page
python3 -m sigilpack emit              # writes dist/
python3 -m sigilpack test              # runs your entry's check
```

`README.md` carries a complete example contract. The rules that catch people:

- `name` is kebab-case and matches the directory.
- `description` says what it does, when to use it, when not to. Target 400 characters, hard ceiling 1,024. Put the trigger words first.
- `body.md` starts with a level one heading, no frontmatter, opens with when to use it and when not to, states the steps in order, and ends with the exit condition. Under 500 lines and under 24,000 bytes, because Antigravity truncates a preloaded body from the bottom.
- `runtime` and `permissions` are required blocks and default to deny. Network needs a justification of 20 characters or more. `exec` must name a script inside the entry. Anything in `credentials` gets a human review.
- `references/` files must exist and must be linked from the body.
- `measurement` is required. `unmeasured` needs a `method` saying how the run will be done. A pass rate is never typed: `sigilpack bench record` writes it from a scored run.
- `check` is one command. It exits 0 when the entry works here, 77 when a package it declares is missing, and anything else is a failure.

### Scripts

Deterministic work goes in `scripts/`, not in the body. A script in `exec` is run by a model that cannot read a traceback, so it carries its own contract:

| Exit | When |
| --- | --- |
| 0 | the command did its work |
| 2 | the input is wrong: no file at that path, not a file, unreadable, or not the format the command needs |
| 77 | a package the entry declares under `runtime` is not installed here |

Both failures print one line on stderr naming the path or the package, and the package case prints the `pip install` line the entry's `runtime.packages` implies. `tests/test_entry_failures.py` runs every shipped script this way and fails on a traceback; add your script's cases there.

### Install, uninstall, doctor

`install` is the first command most people run, so it has its own promises: it writes only inside the install root and its manifest, it refuses to overwrite a directory it did not create, and it skips an entry whose declared `runtime` is not met on this machine rather than installing something that cannot run. `doctor` has to agree with it: an entry `doctor` says cannot run must be one `install` skips. A change to either needs a case in `tests/test_install.py`, run through `python3 -m sigilpack` the way a user runs it.

### The bench task

`bench/tasks.json` holds one task per entry: `id`, `skill`, `prompt`, `required_sections` (may be empty), and `checks` built from the supported types (`contains`, `regex`, `min_lines`). `python3 -m sigilpack bench plan` fails when an entry has no task or a task names a skill that does not exist.

## Add a pack

A pack is a directory under `plugins/<name>/` with `plugin.json`, its skills under `skills/<name>/`, and its own `check`. `SPEC.md` lists what the validator enforces; the ones that matter in review:

- The pack's `permissions` are a ceiling. A skill inside it may not exceed the ceiling, and `exec` and `credentials` must be a subset.
- `basis` lists at least two sources, each with a `url`, a `title`, a `used_for` and the date it was read. A role or a standard that cannot be pointed at does not go in.
- A pack may be stricter than the core. Its own check is where the stricter rule lives.

## The review bar for an entry someone else wrote

Every item is a question a reviewer answers from the diff, not from the description of the change.

1. Is the source recorded? Vendor, URL, the revision actually read, and the licence, in a `runs/` record.
2. Did the study reach exactly one decision, and does the entry match it?
3. Is the text ours? A paraphrase that keeps the structure is the only thing carried forward. Quoted prose is a rejection.
4. Do the declared permissions match what the body and the scripts actually do, and is anything beyond read justified?
5. Does the body open with when not to use it, or does it only say when to use it?
6. Does the body end with a checkable exit condition?
7. Are the numbers in the contract the validator's numbers (description length, body size) rather than estimates?
8. Does the `measurement` block say how the run is done, or claim a result nobody ran?
9. Does every script fail the way the table above says it fails, and is it covered in `tests/`?
10. Does the entry add something this library does not already have, or is it a second copy of an existing procedure?
11. Does it ask the model to fetch, install or read a secret that `runtime` and `permissions` do not declare? That is a rejection whatever else is right.
12. Is the entry's `status` honest? `draft` until a reviewer has read the body as instructions, `reviewed` after that, `stable` only once it has a measured run.

## Issues and pull requests

The templates in `.github/ISSUE_TEMPLATE/` ask for the command, the output and the version, because a report without those is a round trip. The pull request template lists the checks, and a pull request that skips one says why. `CODE_OF_CONDUCT.md` covers how people treat each other here; it is short and it is enforced.

Three labels carry the parts of the repository, so an issue list says at a glance what is being
reported: `entry` for a skill, a pack or the measurement behind it, `cli` for a command, a flag
or an exit code, and `ci` for the workflow, the wheel or the release. The GitHub defaults
(`bug`, `enhancement`, `documentation`, `good first issue`, `help wanted`, `question`) work as
they usually do, and the two templates set `bug` and `enhancement` themselves.

## What CI runs

Every push runs `.github/workflows/validate.yml`:

1. `python3 tools/validate.py`, source, plugin layer and every target.
2. `python3 tools/emit.py --check`, dist is not stale.
3. `python3 tools/check_run_record.py runs/`, every study record is complete.
4. `python3 -m sigilpack measure --check`, the numbers page matches the tree.
5. `python3 -m sigilpack bench plan`, the task set covers every entry.
6. The bench exits 77 and names the variable when no API key is set, so a pass rate cannot be invented.
7. The packages and the system binaries the entries declare are installed first (`pypdf`, `pdfplumber`, `reportlab`, `poppler-utils`, `tesseract-ocr`), so `doctor`'s promise that it names everything that cannot run is tested here and not skipped.
8. `python3 -m unittest discover -s tests`, every tool fails the way it says it fails.
9. `bash examples/run.sh`, both examples end to end against a scratch tree.
10. `pip install -e .`, then the console script runs `version`, `validate`, `measure --check` and `list`.
11. `python3 -m sigilpack test`, every skill and plugin check.
12. A wheel builds, its filename carries the version in `sigilpack/core.py`, it ships `sigilpack/tree/`, `sigilpack list` works with no checkout, `install --dry-run` names the files it would write, and `emit` exits 2.

Run the same list locally before you push. `python3 -m sigilpack validate` and `python3 -m sigilpack test` catch most of it in under two seconds.

A tag push runs a second workflow, `.github/workflows/release.yml`. It checks that the tag matches the version in `pyproject.toml`, re-runs the validator, the emit check and the measure check, builds and checks the sdist and the wheel, and publishes to PyPI through Trusted Publishing. No token is stored for it. `docs/releasing.md` is the checklist.

## Commits

One change per commit, and the message says what changed and why. Conventional Commits, because a stranger reading `git log` should see the shape of the project without opening it:

```
<type>(<scope>): <what changed, in the imperative>

<why it changed, and anything a reader would otherwise have to guess>
```

| Type | Use it for |
| --- | --- |
| `feat` | a new entry, command, target or flag |
| `fix` | something was wrong and now is not |
| `docs` | README, docs/, SPEC, CONTRIBUTING, comments |
| `test` | tests only |
| `refactor` | no behaviour change |
| `build` | packaging, dependencies, the version pair |
| `ci` | workflows |
| `chore` | everything else that is not content: templates, ignore files, housekeeping |

Scope is the area: `cli`, `install`, `validator`, `emit`, `measure`, `bench`, `docs`, `release`, or an entry name. A commit that mixes two concerns is two commits. A commit that touches a generated tree (`dist/`, `sigilpack/tree/`, `measurements/`) says so in the body and was produced by the tool, never by hand.

Do not squash a day of work into one commit. The history is part of what a reader judges, and it is the only record of why a rule exists.

## Versions and the changelog

- One change per commit, with a subject that says what changed and why. No vendor names in commit subjects.
- A version bump touches `pyproject.toml` and `sigilpack/core.py` together, adds a `CHANGELOG.md` entry, and is the only content change in a release commit. `sigilpack validate` fails when the two versions disagree, and when the changelog has no section for the version in the tree.
- `docs/releasing.md` is the release checklist, including what a release does not contain yet.

## What gets a change sent back

- A claim the repo cannot back, in a body, a description or a doc.
- A number typed by hand that a tool computes.
- A file that exists to look complete: an empty template, a roadmap with no dates, a policy nobody enforces.
- Prose copied from another vendor.
- A test that runs a helper instead of the command a model would run.
