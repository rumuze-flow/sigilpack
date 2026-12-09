---
title: "sigilpack host targets: Claude Code, Codex, Antigravity"
description: "The five shapes sigilpack emits, the directory each host loads from, the manifest written for it, and the published limit that decides each shape. Read from the host documentation on 9 December 2026."
path: /targets/
nav: Targets
order: 3
---

# Host targets

One source tree, five artefacts. Each shape follows the host's own published format, and the limit beside it is what decides how the entries are written. Every figure below was read from the host's documentation on 9 December 2026, and the URL it came from is listed at the end.

| Target | Loads from | Manifest written | Limit that decides the shape |
| --- | --- | --- | --- |
| `claude-code` | `.claude/skills/<name>/SKILL.md`, `~/.claude/skills/`, or a plugin's `skills/` | `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` | description plus `when_to_use` truncated at 1,536 characters in the listing; every body line is a recurring cost, because the body stays in context for the rest of the session |
| `codex` | `.agents/skills/<name>/SKILL.md`, scanned from the working directory up to the repo root, plus `$HOME/.agents/skills` | `plugin.json` (portable, Agent Plugins 1.0.0) and `.codex-plugin/plugin.json` | the initial skill list gets at most 2% of the context window, or 8,000 characters when the window is unknown; descriptions are shortened first, then skills are dropped |
| `antigravity` | `skills/<name>/SKILL.md` inside a plugin | `plugin.json` and `.antigravity-plugin/plugin.json` | 800 lines or 46,080 bytes per file read; preloaded body truncated at 24,000 bytes from the bottom; a shared 20,000 token budget across all skills and MCP tools, largest evicted first down to name-only |
| `gemini-cli` | `.agents/skills/<name>/SKILL.md` | `gemini-extension.json` | none published. The manifest schema is unconfirmed, so the validator reports `warn` rather than `ok` |
| `agents` | `.agents/skills/<name>/SKILL.md`, indexed by `AGENTS.md` | none | whatever the reader imposes. This is the lowest common denominator the project can defend |

## The six portable fields

`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`.

claude.ai uploads, the Skills API and `package_skill.py` accept those six and reject anything else with `Unexpected key(s) in SKILL.md frontmatter`. Claude Code itself accepts about twenty fields and ignores the ones it does not know, which is why a skill can pass locally and fail on upload. sigilpack emits only the six, for every target. A host-only field is a field the project does not need.

## How each shape is verified

Each emitted tree is checked by the validator against the format described above, and the checks run in CI on every push. No host was installed and loaded in this repository's CI, so the claim here is that the artefacts match the documented format, not that a model in each host loaded them and produced a transcript. Where the format is unconfirmed, the validator warns instead of claiming a pass.

## Two targets moved inside 90 days

ChatGPT custom GPTs retire on 11 December 2026. Google replaced Gemini CLI with Antigravity CLI on 18 June 2026 for unpaid and Google One users, and says Gemini CLI is not optimised for Gemini 4 Argon. Both targets stay in the list because people still run them.

## Sources

Read on 9 December 2026:

- Claude Code skills: <https://code.claude.com/docs/en/skills>
- Codex skills: <https://learn.chatgpt.com/docs/build-skills>
- Antigravity skills: <https://antigravity.google/docs/skills/>
- Agent Skills overview, the six-field upload set, and the sandbox with no network and no package installation: <https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview>

The table above is the same one in [`docs/targets.md`](https://github.com/rumuze-flow/sigilpack/blob/main/docs/targets.md), which the repository keeps beside the code.
