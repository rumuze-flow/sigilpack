# Security

A skill is instructions that a model will follow. A problem in this repo is therefore either a problem in the tool (it writes something wrong, or checks less than it claims) or a problem in an entry (the instructions do something the contract does not declare). Both are in scope.

## Report a problem

Use the repository's private vulnerability reporting: **Security** tab, **Report a vulnerability**. That keeps the report private until there is a fix. If that button is not available on this repository, contact the maintainer through [rumuze.com](https://rumuze.com) and say you have a security report; do not open a public issue with the details.

Include: what you ran, what you expected, what happened, and the version (`sigilpack version`). For an entry, name the entry and quote the line of `body.md` or the script that concerns you. For the tool, a failing command is better than a description of one.

## What happens next

This is a single-maintainer repository. There is no response-time commitment and no bug bounty, and saying otherwise would be a claim the project cannot keep. What is true today: reports are read, a confirmed problem is fixed on `main` with a test that fails before the fix, and the advisory is published in this repository once a fix exists. If a report needs a decision only the owner can make, it waits for that decision rather than being closed.

## Supported versions

0.1.x is the supported line. 0.1.0 is the only release so far: tag [`v0.1.0`](https://github.com/rumuze-flow/sigilpack/releases/tag/v0.1.0), published to PyPI as [sigilpack 0.1.0](https://pypi.org/project/sigilpack/0.1.0/). `main` runs ahead of the last release, so a fix lands on `main` first and reaches installed users in the next 0.1.x. `docs/releasing.md` states how a release is cut and which line gets fixes.

## What the permission model guarantees

Each guarantee below is enforced by `sigilpack/validate.py` and runs in CI, so it holds for everything in this repository and for anything added under the same checks.

| Guarantee | How it is enforced |
| --- | --- |
| An entry states what it touches | `runtime` and `permissions` are required blocks; a missing one fails the build |
| The default is deny | `filesystem` is `none`, `read` or `read-write`; `network` is a boolean; anything beyond read carries a written justification |
| Network access is argued, not assumed | `network: true` without a justification of 20 characters or more fails the build |
| A skill cannot exceed its pack | The plugin's `permissions` are a ceiling: filesystem rank, network, `exec` and `credentials` must all be within it, or the build fails |
| A reviewer can see the grant without opening the contract | Every emitted tree carries `PERMISSIONS.md`, and the entry's measurement status with it |
| The host receives only portable fields | Emit writes the six portable frontmatter fields and drops host-only ones, so a skill that passes here does not fail an upload |
| An entry that cannot run is never installed silently | `install` probes the packages and binaries the entry declares, skips it with the reason and the `pip install` line, and `doctor` reports the same answer before a user meets it |
| Install writes only where it says | Files go under the install root plus the `.sigilpack-install.json` manifest, which is what `uninstall` reverses; a directory the tool did not create is refused without `--force` |
| A tool fails in a way a caller can act on | Exit 77 for a missing declared package, exit 2 for a bad input, one line on stderr, never a traceback; `tests/test_entry_failures.py` runs every shipped script this way |

## What it does not guarantee

- **No sandbox.** The repo declares what an entry needs; the host decides whether to grant it. Nothing here restricts what a granted entry does at runtime.
- **The body check is mechanical.** A body that instructs a URL fetch, a package install, a secret read or a path write fails the build unless its contract declares it, and `sigilpack doctor` runs the same check against what is installed. It does not catch the same action described in prose. The shipped bodies contain none of the four today, so the permission block is a promise the library does not yet exercise; `docs/security.md` says what that means.
- **No signing and no checksums.** An emitted tree is not verified after it leaves this repository. A tag and an artifact are the plan, not the current state.
- **The emitted trees are instructions, not code review.** `PERMISSIONS.md` tells a reviewer what to look at. It does not tell them the entry is safe.
- **Third-party packages are outside this repo.** `pypdf`, `pdfplumber`, `reportlab` and `pdf2image` are declared by the entries that need them; their own security is theirs.
- **The repository is public, so only the channel keeps a report private.** Private vulnerability reporting holds a report closed until a fix exists; an issue opened with the details is public the moment it is filed.

## The rules we hold ourselves to

The full list is in `docs/security.md`. The short version: no entry instructs a model to fetch a URL, install a package or read a secret that its contract does not declare; no entry tells a model to ignore its instructions or to hide what it did; no entry pipes private data into a network call; and no entry carries another vendor's prose, only our own description of the technique with the licence and revision recorded in `runs/`.
