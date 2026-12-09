# Field matrix

## The six fields that travel

`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`.

claude.ai uploads, the Skills API and `package_skill.py` accept those six and reject any other field with `Unexpected key(s) in SKILL.md frontmatter`. Claude Code accepts about twenty and ignores what it does not recognise, which is how a skill passes locally and fails on upload.

We emit the six, always, for every target. Everything else lives in `skill.json` and in the emitted sidecar.

## Host-only fields we do not emit

`when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `disallowed-tools`, `model`, `effort`, `context`, `agent`, `background`, `hooks`, `paths`, `shell`.

If an entry genuinely needs one, it is not a portable skill. Say so in the run record and keep it out of `skills/`.

## Where each target reads the skill

| Target | Path | Manifest |
| --- | --- | --- |
| claude-code | `.claude/skills/<name>/SKILL.md`, `~/.claude/skills/`, or a plugin's `skills/` | `.claude-plugin/plugin.json` |
| codex | `.agents/skills/<name>/SKILL.md`, scanning up to the repo root | `plugin.json`, `.codex-plugin/plugin.json` |
| antigravity | `skills/<name>/SKILL.md` inside a plugin | `plugin.json`, `.antigravity-plugin/plugin.json` |
| gemini-cli | `.agents/skills/<name>/SKILL.md` | `gemini-extension.json` |
| agents | `.agents/skills/<name>/SKILL.md` | `AGENTS.md` index |

## What goes into `metadata`

A flat map of strings: `sigilpack.version`, `sigilpack.owner`, `sigilpack.runtime`, `sigilpack.permissions`, `sigilpack.source`, `sigilpack.protocol`. Hosts do not act on it. It travels so a copy of the skill can still say where it came from and what it needs.
