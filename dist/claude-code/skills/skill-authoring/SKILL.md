---
name: "skill-authoring"
description: "Write or revise an entry for this library: the description formula, the credit budgets, the permission block and the check. Use when adding a skill, shortening one that is too long, or reviewing one before it ships. Not for studying another vendor's skill."
license: "Apache-2.0"
compatibility: "python3; no third-party packages; network: no"
metadata:
  sigilpack.version: "0.1.0"
  sigilpack.owner: "sigilpack"
  sigilpack.status: "draft"
  sigilpack.runtime: "python3 + 0 packages"
  sigilpack.permissions: "filesystem=read network=false exec=1 credentials=0"
  sigilpack.source: "sigilpack/skills/skill-authoring"
  sigilpack.measurement: "unmeasured, no benefit claimed"
  sigilpack.target: "claude-code"
---

# Writing an entry for this library

A skill is instructions a model follows, loaded only when its description matches. Everything here follows from that: the description decides whether it loads, the body is paid for on every turn after it loads, and the permissions decide what it may touch.

## When to use it

You are adding an entry, rewriting one that grew too long, reviewing someone else's entry, or deciding whether a skill needs a script.

## When not to use it

Studying another vendor's skill. That is `protocols/external-skill-study.md`, and it ends in a decision before any writing starts.

## The description is the product

One paragraph, under 400 characters, three parts in this order:

1. What it does, in verbs the user would use.
2. When to use it, in situations the user would recognise.
3. When not to, one line, naming the near miss.

The near miss matters more than it looks. A description without one matches the neighbouring task and loads a skill that cannot help. `references/budgets.md` has the ceiling each host applies and why 400 is our number, not 1,024.

## The body is a procedure, not an essay

1. Open with when to use and when not to. Two lines each.
2. Give the steps in the order they run, each one an action.
3. Say how the work ends and how the model knows it ended.
4. Say what to do when a step cannot run. Silence there becomes a confident wrong answer.
5. Move every table longer than a screen to `references/` and link it by path.
6. Move every deterministic step to `scripts/` and call it with one command.

If a paragraph explains why the skill exists, cut it. If it stops the model from picking the wrong branch, keep it and make it shorter.

## Progressive disclosure, concretely

| Where | What lives there | Cost |
| --- | --- | --- |
| `description` | matching only | paid every turn, always |
| `body.md` | decisions, order, failure rules | paid from load to end of session |
| `references/` | tables, long procedures, examples | paid only when read |
| `scripts/` | anything a program does better | paid as output, not as text |

A body over 500 lines or 24,000 bytes is not a style problem. Antigravity truncates a preloaded body at 24,000 bytes from the bottom, so the end of the procedure disappears with no error. The validator fails the build at that size.

## What goes in the frontmatter

`references/field-matrix.md` lists the six fields that travel, the host-only fields we never emit, and where each target reads the skill. Read it before adding anything above the body. An entry that needs a host-only field is not a portable skill.

## Permissions

Declare filesystem, network, exec and credentials. The default is deny on all four. `network: true` needs a justification, an `exec` entry must name a script inside the entry, and any credential entry goes to a person for review. If the skill does not need it, write `false`, `[]`, `none`: a declaration of nothing is still a declaration.

## The check

Every entry names one command that exits 0 when the entry works. Prefer a check that can skip: exit 77 when a package is missing and the reason is printed. A check that cannot run is not a pass.

## Before it ships

```
python3 -m sigilpack validate            # source contract, plugin layer and all five targets
python3 -m sigilpack emit                # build dist/
python3 tools/check_run_record.py runs/
```

Then a person reads the body as instructions, not as documentation. That reading is the review gate in `docs/security.md`, and it is the only step here that cannot be automated.

## The technique we have not built yet

The strongest authoring skill in the wild ships an evaluation loop: run every test case with the skill and without it in the same turn, write the assertions before the results land so they are not fitted to the output, grade and aggregate, then look at the comparison. Our entries claim a check but do not yet claim an effect. Adopting that loop is the next entry in `runs/`, not a paragraph here.
