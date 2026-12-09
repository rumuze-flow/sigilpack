# Releasing

The first release is 0.1.0. Publishing is a tag push: `.github/workflows/release.yml` builds the sdist and the wheel, checks them, and uploads to PyPI through Trusted Publishing, so no token lives in the repository, in CI, or on anyone's machine. Even the first upload worked this way, because PyPI accepts a pending publisher for a project name that does not exist yet. This page is the checklist, and it separates what CI verifies from what a person does once.

## The version lives in two files

`pyproject.toml` (`version = "0.1.0"`) and `sigilpack/core.py` (`VERSION = "0.1.0"`). Packaging metadata cannot read a Python constant, so both exist, and `sigilpack validate` fails when they disagree. The changelog section and the tag carry the same number.

Semantic versioning:

- **major** for a change to the source format that breaks an existing entry;
- **minor** for a new entry, a new target, a new command, or a change in what emit writes;
- **patch** for a fix that changes no format and no output shape.

Each entry also carries its own `version` in `skill.json`, independent of the project version. Changing an entry's body or script is at least a minor bump of that entry, and it is the only version a host sees in the emitted metadata.

## The checklist

Run it on a clean `main` whose CI is green.

1. `git status` is clean and CI passed on the commit you are about to tag.
2. Bump both version files, move the `Unreleased` changelog section under the new number with today's date, and leave a fresh `Unreleased`.
3. `rm -rf dist && python3 tools/emit.py`, so dist is rebuilt rather than patched.
4. `python3 tools/validate.py` (0 failed), `python3 tools/emit.py --check`, `python3 tools/check_run_record.py runs/`.
5. `python3 -m sigilpack measure` then `python3 -m sigilpack measure --check`.
6. `python3 -m sigilpack bench plan`, `python3 -m sigilpack test`, `python3 -m unittest discover -s tests`.
7. `python3 tools/build_tree.py` then `python3 tools/build_tree.py --check`, so the shipped tree matches the source.
8. `python3 -m pip wheel . -w build/ --no-deps`, and confirm the wheel filename carries the version and that it contains `sigilpack/tree/`.
9. Tag: `git tag -a v<version> -m "sigilpack <version>"`, push the commit and the tag.
10. Create the GitHub release from the tag, with the changelog section as the notes, and attach the wheel plus a tarball of `dist/`.
11. Push the tag. `.github/workflows/release.yml` does the rest: it fails unless the tag matches the version in `pyproject.toml`, re-runs the validator, the emit check and the measure check, builds and checks the sdist and the wheel, and uploads both to PyPI through Trusted Publishing. Watch the run; the release is not done until it is green.

A publish cannot be undone: a release can be yanked but not deleted, and the name is claimed permanently by the first upload.

Steps 1 to 8 are the same commands CI runs, so a green run is the evidence for them. Steps 9 and 10 were run for 0.1.0 on 9 Dec 2026.

## No API token anywhere

An API token was tried once while setting 0.1.0 up and was abandoned. PyPI accepts a pending publisher registered against a project name rather than a project, so the very first upload already went through OIDC. There is no token in the repository, none in CI, and none on the owner's machine. A token would only come back into play if someone had to publish by hand, which the checklist no longer asks for.

## Setting up Trusted Publishing (done once, for 0.1.0)

On PyPI, at <https://pypi.org/manage/account/publishing/>, add a pending publisher with exactly these fields:

| Field | Value |
| --- | --- |
| PyPI project name | `sigilpack` |
| Owner | `rumuze-flow` |
| Repository name | `sigilpack` |
| Workflow name | `release.yml` |
| Environment name | `pypi` |

The workflow name is the file name, `release.yml`, not its `name:` line. The environment must be `pypi` because that is the environment the publish job declares; if the two disagree, PyPI rejects the token and the run fails with an OIDC error. In the repository, the `pypi` environment can be given required reviewers so a tag push waits for a person before it publishes.

Once the publisher exists, the tag push is the whole release. There is no secret to rotate and nothing to paste.

## What a release contains

- the tagged source tree;
- `dist/`, the five emitted target trees, generated from the source and never edited;
- the wheel, which installs the CLI and the entries under `sigilpack/tree/`;
- the changelog section.

## What it does not contain yet

- **A writable tree.** The wheel carries the entries, so `install`, `uninstall`, `doctor`, `list` and `show` work with no checkout. Commands that write or check generated trees (`emit`, `validate`, `measure`, `rename`, `bench`) exit 2 and ask for a checkout or `SIGILPACK_ROOT`.
- **Checksums or signatures.** An emitted tree is not verified after it leaves here. The plan is a `sha256sum` file over the wheel and the dist tarball, attached to the release; it is not written yet.
- **A registry upload from CI.** 0.1.0 is on PyPI, published by `release.yml` from the tag push, with no token. The name `sigilpack` was unclaimed on PyPI and npm on 9 Dec 2026 and is now claimed on PyPI by this project.
- **Measured pass rates.** Unless the release notes say otherwise, every entry is still `unmeasured`, because a pass rate needs a run with a model API key.

## Verified, and where

| Claim | Evidence |
| --- | --- |
| The package installs and the console script runs | CI: `pip install -e .`, then `sigilpack version`, `validate`, `measure --check`, `list` |
| A wheel builds and carries the version | CI: `pip wheel . --no-deps`, filename asserted against `sigilpack/core.py` |
| The wheel carries the entries and works with no checkout | CI: `sigilpack list` from the installed wheel, `install --dry-run` in a temp directory, `emit` exits 2 with the one-line message |
| Install, dry run and uninstall behave | `tests/test_install.py`, run by `sigilpack test` and by CI |
| A tag, a GitHub release, an attached artifact | run for 0.1.0 on 9 Dec 2026: <https://github.com/rumuze-flow/sigilpack/releases/tag/v0.1.0> |
| A trusted publish from CI | run for 0.1.0 on 9 Dec 2026: <https://github.com/rumuze-flow/sigilpack/actions/runs/48216702389>, every step green, no token involved |
| The published package installs | `pip install sigilpack` in a clean virtual environment, then `sigilpack version`, `list`, `doctor` and `install --dry-run` from the installed package |

## Rolling back

A tag is never moved. A bad release is fixed forward with a patch version and a changelog entry that says what was wrong. A release that should never have shipped is marked withdrawn in the changelog, and its artifacts are deleted from the release page; the tag stays so anyone holding it can see what they have.
