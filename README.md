# sigilpack

[![CI](https://github.com/rumuze-flow/sigilpack/actions/workflows/validate.yml/badge.svg)](https://github.com/rumuze-flow/sigilpack/actions/workflows/validate.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/rumuze-flow/sigilpack?display_name=tag&sort=semver)](https://github.com/rumuze-flow/sigilpack/releases)

One source tree per skill, emitted into every host's shape, checked before it ships.

A skill library is cheap to write and expensive to get wrong: a skill the host never loads because its description was cut, a task that takes eight tool round-trips where four would do, a saving nobody measured. This repository is built around those three, and it says where it has not measured yet.

Made by [rumuze](https://rumuze.com). The tool is sigilpack; the brand is rumuze. Apache-2.0.

The website is generated from this repository and deployed from it: <https://rumuze-flow.github.io/sigilpack>. Every release gets its own article, built from the tag rather than written by hand. How that works: [`docs/site.md`](docs/site.md).

## What it is

Fourteen entries (two core skills and a twelve-skill security pack) in one source format, a CLI that emits them for five hosts, a validator that checks the source, the plugin layer and every emitted artefact, and an installer that puts them where a host reads them. Every entry declares what it needs and what it may touch. Nothing claims a benefit it has not measured.

## How far each target is verified

No host has loaded one of these entries with us watching. The format is verified: every emitted file is
checked field by field against the host's own documentation, read on the date recorded, and
[`docs/verification.md`](docs/verification.md) says per target which document, what was checked, and what
nobody has watched happen. If you have the host installed, that page ends with the steps to produce the
transcript we could not; a transcript that shows the skill listed is not the same as one that shows it
used.

## Install

Python 3.10 or newer, no dependencies. From PyPI:

```bash
pip install sigilpack
sigilpack version
```

The package carries the entries, so an installed copy needs no source tree beside it. To work on sigilpack itself, a checkout runs the same command without installing anything (`python3 -m sigilpack doctor`), and `pip install -e .` gives you the `sigilpack` command with the source beside it. Every release is published by a tag push through PyPI Trusted Publishing, with no token stored anywhere.

## Quickstart

Get the `sigilpack` command first: `pip install sigilpack`, or `pip install -e .` in a checkout. Then, in the project you want the skills in:

```bash
cd ~/my-project                 # a project that already uses Claude Code, Codex, Gemini CLI, Antigravity or AGENTS.md
sigilpack doctor                # what this machine is missing, and which host it found
sigilpack install --dry-run     # every file and path it would write, nothing written
sigilpack install               # writes into .claude/skills or .agents/skills
sigilpack uninstall             # removes exactly what install wrote
```

`install` skips any entry missing a required package or binary here and prints the `pip install` line, because an entry that installs and cannot run is worse than one that is not there. A missing optional piece never skips an entry: it installs, and one note says what still works without it. `--all` installs it anyway. `doctor` exits 1 when an entry cannot run, so a script can gate on it.

## One real run

`sigilpack doctor` on a machine with `pypdf` installed, captured on 9 Dec 2026:

![sigilpack doctor output](docs/images/doctor.png)

`sigilpack install` in a project that already has a `.claude/` directory:

```
$ sigilpack install
installed 14 entries into /tmp/demo3/.claude/skills (claude-code, project)
  pdf-documents
  skill-authoring
  threat-model
  secure-code-review
  appsec-verify
  web-pentest
  api-security
  supply-chain
  cloud-iac
  detection-logging
  incident-response
  vuln-triage
  ai-agent-security
  secure-sdlc
60 files written, manifest at /tmp/demo3/.claude/skills/.sigilpack-install.json
sigilpack did not touch host settings, AGENTS.md, CLAUDE.md or any file outside that directory

$ sigilpack uninstall
removed 14 entries from /tmp/demo3/.claude/skills: 60 files
```

The examples directory runs end to end in one command, from a scratch copy of the tree:

```bash
bash examples/run.sh
```

## Usage

| Command | What it does |
| --- | --- |
| `sigilpack doctor` | what is missing here, which entries cannot run, which host it found, what it will and will not touch |
| `sigilpack install` | write the entries into a host's skill directory; `--dry-run`, `--target`, `--scope`, `--entry`, `--all`, `--force` |
| `sigilpack uninstall` | remove exactly what install wrote, from its manifest |
| `sigilpack list`, `show` | the entries and their contracts |
| `sigilpack validate` | the source, the plugin layer and every emitted artefact |
| `sigilpack emit` | write `dist/` for five hosts; `--check` fails when it is stale |
| `sigilpack measure` | compute the cost of every entry and target; `--check` fails when the page is stale |
| `sigilpack bench plan\|run\|record` | the pass-rate harness, with and without an entry |
| `sigilpack test` | every entry's own check, plus the repository tests |

Every flag, every exit code, and what each doctor check verifies: [`docs/cli.md`](docs/cli.md).

## The honest limits

- **No pass rates.** Fourteen entries, zero measured. `sigilpack bench run` needs `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`; without one it exits 77 and names the variable. Every entry says `unmeasured` in its contract, its `PERMISSIONS.md` and its emitted metadata.
- **The body check is mechanical.** A body that instructs a URL fetch, a package install, a secret read or a path write fails the build unless its contract declares it. A body that describes the same action in prose still passes, so reading the body stays the reviewer's job.
- **No sandbox, no signing, no checksums.** The repository states what an entry needs; the host decides whether to give it. Nothing verifies an emitted tree after it leaves here.
- **The package installs entries; it does not build them.** `emit`, `validate`, `measure`, `rename` and `bench` need a checkout and exit 2 with a message when there is none.
- **One host manifest is unconfirmed.** `gemini-extension.json` carries the three fields we could verify. The schema is not published, so the validator reports `warn` rather than `ok`.
- **Small.** One maintainer, fourteen entries, no external contributors yet. The bar a contribution has to clear is in `CONTRIBUTING.md`.

## Where things are

| Path | What it holds |
| --- | --- |
| [`docs/README.md`](docs/README.md) | the index for every page under `docs/` |
| [`SPEC.md`](SPEC.md) | the source format: contract keys, body rules, plugin rules, what emit guarantees and refuses |
| [`docs/cli.md`](docs/cli.md) | every command, every flag, the exit codes |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | how to add an entry or a pack, the review bar, what CI runs, the commit convention |
| [`SECURITY.md`](SECURITY.md) | how to report a problem, and what the permission model does and does not guarantee |
| [`CHANGELOG.md`](CHANGELOG.md) | what changed in each version |
| [`examples/`](examples/) | a working skill and a working pack, run by one command |
| [`skills/`](skills/), [`plugins/`](plugins/) | the entries and the first pack |
| [`dist/`](dist/) | generated for five hosts, never edited |
| [`protocols/`](protocols/), [`runs/`](runs/) | the study run on other people's skills, and one record per study |
| [`docs/measurements.md`](docs/measurements.md) | the computed numbers, written by `sigilpack measure` |
| [`site/`](site/) | the website generator, its templates, its content and its checks |

## Contributing, security, licence

Read [`CONTRIBUTING.md`](CONTRIBUTING.md) before writing an entry, and [`SECURITY.md`](SECURITY.md) before reporting a problem. [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) covers how people treat each other here. Apache-2.0, see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).
