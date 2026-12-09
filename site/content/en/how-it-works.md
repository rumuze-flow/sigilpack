---
title: "How sigilpack works: one source tree, five host shapes"
description: "The pipeline from skill.json to a host's skill directory: validate, emit, install, doctor, measure. The character budgets each step enforces, and what the validator refuses to ship."
path: /how-it-works/
nav: How it works
order: 2
---

# How it works

A skill is a short instruction file a model loads when a task matches it. That makes two things expensive to get wrong: a skill the host never loads, because its description was cut from the catalog, and a skill that loads but contradicts what it declares it may touch. sigilpack is built around those two, in five steps.

## The pipeline

1. **Source.** One directory per entry: `skill.json` for the contract, `body.md` for the procedure, `references/` for detail read on demand, `scripts/` for work that should run rather than be read.
2. **Validate.** The source tree, the plugin layer, every emitted artefact, the catalog budget against each host's cut, the version pair, and the documentation index. A failure stops the build.
3. **Emit.** `dist/` for each target, from the same source. Only the six portable frontmatter fields leave the repository.
4. **Install.** The entries are written into the directory the host reads from, with a manifest that makes the reverse exact.
5. **Doctor.** What this machine is missing, which host it found, and what the tool will and will not touch.

## What one entry is

| File | What it holds |
| --- | --- |
| `skill.json` | name, description, version, targets, runtime, permissions, references, measurement status |
| `body.md` | the procedure: steps in order, the command to run where one exists, and an exit condition the model can check |
| `references/` | one file per job, named for the job, linked from the body so the link is checkable |
| `scripts/` | deterministic work, so its output enters context and its code does not |

## The budgets it enforces

Hosts cut what they load, and each cut lands in a different place. These are the rules the entries are written to, from `docs/credits.md`.

- **The description is the only part that must survive truncation.** Codex cuts the catalog at 2 percent of the context window, or 8,000 characters when the window is unknown. Antigravity counts every description against a 20,000 token budget shared with every other skill and MCP tool. A cut description is a skill that never loads.
- **Under 400 characters, not 1,024.** The standard ceiling is 1,024. At 400 characters a description stays whole in a crowded list, which is the only property that can be defended from here.
- **The body has to survive the preload cut.** Antigravity truncates a preloaded body at 24,000 bytes from the bottom and keeps the top. Entries stay under 500 lines and under 24,000 bytes, with the exit condition never last.
- **The library has a budget too.** The validator fails the build when the emitted listing passes 8,000 characters and warns at 6,400.

The site you are reading reports the same numbers: a catalog of {{catalog_min}}–{{catalog_max}} characters across {{entries}} entries, which is {{tokens_min}}–{{tokens_max}} tokens at four characters per token. That is inside every cut listed above, and the measurement page says so with the per-entry figures beside it.

## What the validator refuses

- An entry whose `runtime` or `permissions` block is missing.
- `network: true` without a written justification of twenty characters or more.
- A skill whose permissions exceed its pack's: the pack's grant is a ceiling, not a suggestion.
- An emitted tree that no longer matches the source.
- A catalog that passes the host's truncation cut.
- A page under `docs/` that the documentation index does not list.
- A measurements page that disagrees with the tree.

## Measurement, and the part that is not measured

Cost is computed from the files, so it cannot drift: `sigilpack measure` writes the per-entry table and `--check` fails when the page and the tree disagree.

A pass rate is different. It needs a model run twice per task, with the entry and without it, on the same starting state. `sigilpack bench run` does that and needs `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`; without a key it exits 77 and names the missing variable. Today {{measured}} of {{entries}} entries are measured, and every entry says `unmeasured` in its contract, in its `PERMISSIONS.md` and in the metadata of every emitted artefact. The site does not average that away.

## Run it on your own machine

```bash
git clone https://github.com/rumuze-flow/sigilpack
cd sigilpack
python3 -m sigilpack validate    # the source, the plugin layer, every artefact
python3 tools/emit.py --check    # is dist/ still what the source says
python3 -m sigilpack measure     # the cost table, recomputed
bash examples/run.sh             # a skill and a pack, end to end
```

No dependencies, Python {{python_floor}} or newer. The full command reference is [`docs/cli.md`](https://github.com/rumuze-flow/sigilpack/blob/main/docs/cli.md).
