# Releasing

The first release is 0.1.0. The tag and the GitHub release are made by the maintainer; the PyPI upload needs an API token, which only the project owner can mint. This page is the checklist, and it separates what CI verifies from what has to be done by hand once.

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
11. Build the sdist and the wheel, check them, and upload to PyPI:
    ```bash
    python3 -m pip install --upgrade build twine
    python3 -m build
    python3 -m twine check dist/*
    python3 -m twine upload dist/*
    ```
    The upload needs a PyPI API token in `TWINE_USERNAME=__token__` and `TWINE_PASSWORD`. It cannot be undone: a release can be yanked but not deleted, and the name is claimed permanently by the first upload. Nothing has been uploaded yet.

Steps 1 to 8 are the same commands CI runs, so a green run is the evidence for them. Steps 9 and 10 have never been executed in this repository.

## What a release contains

- the tagged source tree;
- `dist/`, the five emitted target trees, generated from the source and never edited;
- the wheel, which installs the CLI and the entries under `sigilpack/tree/`;
- the changelog section.

## What it does not contain yet

- **A writable tree.** The wheel carries the entries, so `install`, `uninstall`, `doctor`, `list` and `show` work with no checkout. Commands that write or check generated trees (`emit`, `validate`, `measure`, `rename`, `bench`) exit 2 and ask for a checkout or `SIGILPACK_ROOT`.
- **Checksums or signatures.** An emitted tree is not verified after it leaves here. The plan is a `sha256sum` file over the wheel and the dist tarball, attached to the release; it is not written yet.
- **A registry upload.** No sdist has been built in CI and nothing has been uploaded to PyPI. The name `sigilpack` was unclaimed on PyPI and npm on 9 Dec 2026, which means free, not reserved.
- **Measured pass rates.** Unless the release notes say otherwise, every entry is still `unmeasured`, because a pass rate needs a run with a model API key.

## Verified, and where

| Claim | Evidence |
| --- | --- |
| The package installs and the console script runs | CI: `pip install -e .`, then `sigilpack version`, `validate`, `measure --check`, `list` |
| A wheel builds and carries the version | CI: `pip wheel . --no-deps`, filename asserted against `sigilpack/core.py` |
| The wheel carries the entries and works with no checkout | CI: `sigilpack list` from the installed wheel, `install --dry-run` in a temp directory, `emit` exits 2 with the one-line message |
| Install, dry run and uninstall behave | `tests/test_install.py`, run by `sigilpack test` and by CI |
| A tag, a GitHub release, an attached artifact | never run |
| A PyPI upload | never run; needs an owner-minted API token |

## Rolling back

A tag is never moved. A bad release is fixed forward with a patch version and a changelog entry that says what was wrong. A release that should never have shipped is marked withdrawn in the changelog, and its artifacts are deleted from the release page; the tag stays so anyone holding it can see what they have.
