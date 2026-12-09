---
title: "sigilpack: portable agent skills, checked before they ship"
description: "One source tree per skill, emitted into the shape Claude Code, Codex, Antigravity, Gemini CLI and AGENTS.md each load, and validated before it ships. 14 entries, 5 targets, no dependencies."
path: /
nav: Home
order: 1
template: home
hero_kicker: Portable agent skills
hero_title: One source tree per skill. Every host. Checked before it ships.
hero_lede: sigilpack keeps a skill library in one format, emits it into the shape each host actually loads, and refuses to ship a tree that contradicts itself. Fourteen entries, five host targets, no dependencies.
---

## What it does

<ul class="grid">
<li class="card"><h3>Validate</h3><p>The source tree, the plugin layer and every emitted artefact, plus the catalog budget against each host's truncation cut. A tree that contradicts its own contract does not ship.</p></li>
<li class="card"><h3>Emit</h3><p><code>dist/</code> for <code>claude-code</code>, <code>codex</code>, <code>antigravity</code>, <code>gemini-cli</code> and <code>agents</code>. Only the six portable frontmatter fields leave the repository, so a skill that passes here does not fail an upload.</p></li>
<li class="card"><h3>Install</h3><p>Writes into the directory the host reads from, detected or named, with a manifest that makes <code>uninstall</code> exact. An entry missing a <em>required</em> package is skipped, with the reason and the <code>pip install</code> line. A missing optional piece never skips an entry: the PDF entry without poppler or tesseract still installs, and prints one note that everything except OCR works.</p></li>
<li class="card"><h3>Doctor</h3><p>The interpreter, the host it found, every entry that cannot run here and why, and what the tool will and will not touch. Exit 1 when an entry cannot run, so a script can gate on it.</p></li>
<li class="card"><h3>Measure</h3><p>The cost of every entry and target, computed from the files, written to a page that <code>--check</code> fails when it goes stale. No number is typed by hand.</p></li>
<li class="card"><h3>Bench</h3><p>The pass-rate harness, with and without an entry. Without a model API key it exits 77 and names the variable instead of producing a number.</p></li>
</ul>

## The numbers, as the repository computes them

| Measure | Value |
| --- | --- |
| Entries | {{entries}}, two core skills and a twelve-skill security pack |
| Host targets | {{targets}} |
| Skill catalog | {{catalog_min}}–{{catalog_max}} characters, which is {{tokens_min}}–{{tokens_max}} tokens at four characters per token |
| One entry's body | {{body_min}}–{{body_max}} characters, before any reference it opens |
| Measured pass rates | {{measured}} of {{entries}}. Every entry says `unmeasured`, and the site says so too |

## Install

```bash
pip install sigilpack
cd ~/my-project
sigilpack doctor          # what this machine is missing, and which host it found
sigilpack install         # writes into .claude/skills or .agents/skills
```

Python {{python_floor}} or newer, no dependencies. From a checkout instead, `pip install -e .` gives you the same command with the source beside it.

## The honest limits

<ul class="grid">
<li class="card"><h3>No pass rates</h3><p>{{measured}} of {{entries}} entries are measured. The bench needs <code>ANTHROPIC_API_KEY</code> or <code>OPENAI_API_KEY</code>, and without one it refuses to invent a figure. Every entry prints <code>unmeasured</code> in its own contract.</p></li>
<li class="card"><h3>The body check is mechanical</h3><p>A body that instructs a URL fetch, a package install, a secret read or a path write fails the build unless its contract declares it. Prose that describes the same action is not caught, and the shipped bodies contain none of the four.</p></li>
<li class="card"><h3>No sandbox, no signing</h3><p>The repository declares what an entry needs; the host decides whether to grant it. Nothing verifies an emitted tree after it leaves here.</p></li>
<li class="card"><h3>One manifest is unconfirmed</h3><p><code>gemini-extension.json</code> carries the three fields that could be verified. The schema is not published, so the validator reports <code>warn</code> rather than <code>ok</code>.</p></li>
<li class="card"><h3>Small</h3><p>One maintainer, {{entries}} entries, no external contributors yet. The bar a contribution has to clear is in <code>CONTRIBUTING.md</code>, and it is not lowered for this page.</p></li>
</ul>

## Where to go next

- [How it works]({{base}}/how-it-works/): the pipeline, the budgets, and what the validator refuses.
- [Host targets]({{base}}/targets/): the five shapes, and the published limits that decide each one.
- [Security model]({{base}}/security/): what a skill can do to a team, and what this repository checks versus what it cannot.
- [Releases]({{base}}/releases/): every tag, with an article per release generated from the tag itself.
- [FAQ]({{base}}/faq/): the questions the README raises, answered plainly.
