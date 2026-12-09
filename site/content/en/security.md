---
title: "Security model: what a skill can do to a team"
description: "Every entry declares its filesystem, network, exec and credential needs, the default is deny, and a pack's grant is a ceiling. What the checks enforce, and the five things they do not guarantee."
path: /security/
nav: Security
order: 4
---

# Security model

A skill is instructions that a model will follow. That makes a problem in a skill library either a problem in the tool, which writes something wrong or checks less than it claims, or a problem in an entry, whose instructions do something its contract does not declare. Both are in scope here.

## What the checks guarantee

Each guarantee below is enforced by the validator and runs in CI, so it holds for everything in the repository and for anything added under the same checks.

| Guarantee | How it is enforced |
| --- | --- |
| An entry states what it touches | `runtime` and `permissions` are required blocks; a missing one fails the build |
| The default is deny | `filesystem` is `none`, `read` or `read-write`; `network` is a boolean; anything beyond read carries a written justification |
| Network access is argued, not assumed | `network: true` without a justification of twenty characters or more fails the build |
| A skill cannot exceed its pack | The pack's `permissions` are a ceiling: filesystem rank, network, `exec` and `credentials` must all be within it, or the build fails |
| A reviewer sees the grant without opening the contract | Every emitted tree carries `PERMISSIONS.md`, with the entry's measurement status beside it |
| The host receives only portable fields | Emit writes the six portable frontmatter fields and drops host-only ones |
| An entry that cannot run is never installed silently | `install` probes the packages and binaries an entry declares, skips it with the reason and the `pip install` line, and `doctor` reports the same answer first |
| Install writes only where it says | Files go under the install root plus the manifest, which is what `uninstall` reverses; a directory the tool did not create is refused without `--force` |
| A tool fails in a way a caller can act on | Exit 77 for a missing declared package, exit 2 for bad input, one line on stderr, never a traceback |

## What it does not guarantee

- **No sandbox.** The repository declares what an entry needs; the host decides whether to grant it. Nothing here restricts what a granted entry does at runtime.
- **The body check is mechanical.** A URL fetch, a package install, a secret read or a path write named in a body fails the build unless the contract declares it. The shipped bodies contain none of the four today, so the permission block is a promise nothing in the library exercises in either direction. A body that describes the same action in prose is not caught.
- **No signing and no checksums.** An emitted tree is not verified after it leaves the repository.
- **The emitted trees are instructions, not code review.** `PERMISSIONS.md` tells a reviewer what to look at. It does not tell them the entry is safe.
- **Third-party packages are outside the repository.** `pypdf`, `pdfplumber`, `reportlab` and `pdf2image` are declared by the entries that need them; their own security is theirs.

## Vetting a third-party pack

The repository keeps an intake gate for skills it did not write: `protocols/external-skill-study.md` is an eleven-step study run on someone else's skill before anything from it is carried forward, and `runs/` holds one record per study, checked by `python3 tools/check_run_record.py runs/`.

The short version of what a reviewer is asked to establish, from `docs/security.md`: no entry instructs a model to fetch a URL, install a package or read a secret its contract does not declare; no entry tells a model to ignore its instructions or hide what it did; no entry pipes private data into a network call; and no entry carries another vendor's prose, only the project's own description of the technique, with the licence and revision recorded.

## For a team

The `rumuze-sec-team` pack ships twelve security skills: threat modelling, secure code review, application security verification, web penetration testing, API security, supply chain, cloud and infrastructure as code, detection and logging, incident response, vulnerability triage, AI agent security, and a secure SDLC. Each works to a named framework version recorded in the pack's `SOURCES.md`, and each states what it deliberately leaves out in `NOTES.md`.

A pack cannot grant its skills more than it holds, so a team that reviews one pack's permissions has reviewed the ceiling for all twelve.

## Report a problem

Use the repository's private vulnerability reporting: **Security** tab, then **Report a vulnerability**, at <https://github.com/rumuze-flow/sigilpack/security/advisories/new>. That keeps the report private until there is a fix. If the button is not available, contact the maintainer through [rumuze.com](https://rumuze.com) and say you have a security report rather than opening a public issue with the details.

Include what you ran, what you expected, what happened, and the version from `sigilpack version`. For an entry, name the entry and quote the line of `body.md` or the script that concerns you.

This is a single-maintainer, pre-release project. There is no response-time commitment and no bug bounty, and saying otherwise would be a claim it cannot keep. What is true today: reports are read, a confirmed problem is fixed on `main` with a test that fails before the fix, and an advisory is published once a fix exists.
