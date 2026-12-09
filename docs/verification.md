# How far each target is verified

Two different questions hide inside "it works on Claude Code, Codex and the rest": does the emitted tree
match the format the host documents, and has the host ever actually loaded it. This page answers both,
separately, and does not let the first stand in for the second.

**No host has loaded one of these entries with us watching.** Every target below is verified against its
documentation, field by field, on the date named. That is a real check and it is not a load. If you run
one of these hosts, the last section tells you how to close the gap, and we would rather have your
transcript than our assertion.

The machine-readable version of this table is `protocols/host-verification.json`, and
`sigilpack validate` fails when a target is missing from it, when a source is not a URL, when
`real_load` and `verified_by` disagree, or when a target does not say what nobody has checked.

| Target | Loads from | Verified against | Real load | What nobody checked |
| --- | --- | --- | --- | --- |
| `claude-code` | `.claude/skills/<name>/SKILL.md`, or a plugin's `skills/` | [Claude Code skills](https://code.claude.com/docs/en/skills) | no | that the host lists the skill, and that the description survives its truncation |
| `codex` | `.agents/skills/<name>/SKILL.md`, scanned upward from the working directory | [Codex build skills](https://learn.chatgpt.com/docs/build-skills) | no | that discovery works in a real working tree, and the order it shortens descriptions in |
| `antigravity` | `skills/<name>/SKILL.md` inside a plugin | [Antigravity skills](https://antigravity.google/docs/skills/) | no | that it preloads the body, and that the shared token budget evicts as documented |
| `gemini-cli` | `.agents/skills/<name>/SKILL.md` | [Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) | no | the manifest schema, which is unpublished, and the load path itself |
| `agents` | `.agents/skills/<name>/SKILL.md`, indexed by `AGENTS.md` | [Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) | no | that any specific reader follows the index |

All five were read on 9 Dec 2026. The six portable frontmatter fields, the ceilings and the emitted file
shapes are the same for every target; `docs/targets.md` is where those numbers and their sources live.

## Producing the transcript we could not

If you have one of these hosts installed, this is the whole job, and it takes about five minutes:

```
python3 -m sigilpack emit --out /tmp/proof          # or pip install sigilpack, then sigilpack emit
cd /tmp/proof/claude-code                           # or codex, antigravity, gemini-cli
# start the host in this directory and ask it what skills it has, then ask it to
# use one of them on a small task
```

For Claude Code that is `claude` in that directory, then `/skills` (or asking "which skills do you
have?"), then a task the skill is meant to help with. Keep the terminal output, the exact commands and
the version (`claude --version`). Put it in `runs/` as a Markdown file with a frontmatter block naming
the host, its version, the date and the entry, the way the other run records in `runs/` do, then flip
that target in `protocols/host-verification.json` to `verified_by: "real-load"` and `real_load: true`,
and change the test that asserts nothing claims a load yet.

Two things to watch for, because they are the failures this repository exists to prevent: the host may
list the skill but never load the body, and it may truncate the description so far that the skill stops
being picked. A transcript that shows the skill listed is not the same as one that shows it used.
