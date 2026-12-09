---
title: "sigilpack FAQ: install, hosts, and what a skill costs"
description: "Short answers to the questions the README raises: which hosts load the skills, what a skill costs in context, whether it is free, what it does not measure, and how to add your own entry."
path: /faq/
nav: FAQ
order: 5
faq: true
---

# Frequently asked questions

## What is sigilpack?

sigilpack is a command-line tool that keeps a library of agent skills in one source format and emits it into the shape each host loads. It validates the source, the plugin layer and every emitted artefact before anything ships, installs the entries into a host's skill directory, and reports what a machine is missing. It is written in Python with no dependencies and released under Apache-2.0.

## Which AI agent hosts does it support?

Five targets: `claude-code`, `codex`, `antigravity`, `gemini-cli` and `agents` for anything that reads `AGENTS.md`. Each target has its own directory layout and manifest, listed on the [host targets]({{base}}/targets/) page with the published limit that decides its shape. One manifest, `gemini-extension.json`, is unconfirmed because its schema is not published, and the validator reports a warning for it instead of a pass.

## Is sigilpack free?

Yes. The code is Apache-2.0 and installs from PyPI with `pip install sigilpack`. There is no paid tier and no account. The only network call the tool makes is the bench harness, which uses the API key you give it.

## How much context does a skill cost?

Each entry's body is {{body_min}} to {{body_max}} characters before it opens a reference, and the full catalog of {{entries}} entries is {{catalog_min}} to {{catalog_max}} characters depending on the target, which is {{tokens_min}} to {{tokens_max}} tokens at four characters per token. Those figures are computed from the files by `sigilpack measure`, and the build fails when the published page and the tree disagree.

## Do I need a model API key to use sigilpack?

No, for everything except the pass-rate harness. `validate`, `emit`, `install`, `uninstall`, `doctor`, `list`, `show`, `measure` and `test` run with no key. `sigilpack bench run` needs `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`, and without one it exits 77 and names the missing variable rather than producing a number.

## How is this different from copying SKILL.md files into .claude/skills?

Copying works until the same skill has to exist for a second host, or until the library outgrows the catalog the host will load. sigilpack keeps one source, emits every host's shape from it, checks that the emitted tree still matches the source, checks the catalog against each host's truncation cut, and writes a manifest so the install can be reversed exactly. It also refuses to install an entry whose declared packages are missing here, and says which ones.

## Does sigilpack prove that a skill makes a model better?

Not yet. {{measured}} of {{entries}} entries have a measured pass rate. The harness exists and runs each task with and without the entry, but it needs a model key, and until those runs exist every entry is marked `unmeasured` in its contract, in its `PERMISSIONS.md` and in the metadata of every emitted artefact. The cost side is measured; the benefit side is not.

## What happens if an entry needs a package I do not have?

`sigilpack install` probes the packages and binaries each entry declares and skips the entry with the reason and the `pip install` line to fix it, because an entry that installs and cannot run is worse than one that is not there. `sigilpack doctor` gives the same answer before you install anything, and exits 1 when an entry cannot run so a script can gate on it. `--all` installs anyway.

## Can a team use it?

Yes, and the security model is written for that. Every entry declares its filesystem, network, exec and credential needs, the default is deny, and a pack's permissions are a ceiling its skills cannot exceed. Every emitted tree carries `PERMISSIONS.md` so a reviewer can see the grant without opening the contract. What the checks do not cover, including the absence of a sandbox and the fact that a body is not checked against its own contract, is listed on the [security model]({{base}}/security/) page.

## How do I add my own skill?

Write one directory with `skill.json` and `body.md`, run `sigilpack validate`, then `sigilpack emit --check` and `sigilpack test`. The format is specified in `SPEC.md` and the review bar for a contribution is in `CONTRIBUTING.md`; both are in the [repository](https://github.com/rumuze-flow/sigilpack). The validator fails a new entry that leaves out `runtime`, `permissions` or the measurement block, which is deliberate: an entry that cannot say what it touches does not ship.
