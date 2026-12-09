# Targets

Five artifacts from one source tree. Every number below was read on 9 Dec 2026 and the URL is the one it came from.

| Target | Loads from | Manifest we write | Limits that decide the shape |
| --- | --- | --- | --- |
| `claude-code` | `.claude/skills/<name>/SKILL.md`, `~/.claude/skills/`, or a plugin's `skills/` | `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` | frontmatter `description` plus `when_to_use` truncated at 1,536 characters in the listing; every body line is a recurring cost because the body stays in context for the rest of the session |
| `codex` | `.agents/skills/<name>/SKILL.md`, scanned from the working directory up to the repo root, plus `$HOME/.agents/skills` | `plugin.json` (portable, Agent Plugins 1.0.0) and `.codex-plugin/plugin.json` | the initial skill list gets at most 2% of the context window, or 8,000 characters when the window is unknown; descriptions are shortened first, then skills are dropped |
| `antigravity` | `skills/<name>/SKILL.md` inside a plugin | `plugin.json` and `.antigravity-plugin/plugin.json` | 800 lines or 46,080 bytes per file read; preloaded body truncated at 24,000 bytes from the bottom; a shared 20,000 token budget across all skills and MCP tools, largest evicted first down to name-only |
| `gemini-cli` | `.agents/skills/<name>/SKILL.md` | `gemini-extension.json` | none published. The manifest schema is unconfirmed, so the validator reports `warn` |
| `agents` | `.agents/skills/<name>/SKILL.md`, indexed by `AGENTS.md` | none | whatever the reader imposes. This is the lowest common denominator we can defend |

Sources, read 9 Dec 2026:

- Claude Code skills: https://code.claude.com/docs/en/skills
- Codex skills: https://learn.chatgpt.com/docs/build-skills
- Antigravity skills: https://antigravity.google/docs/skills/
- Agent Skills overview, six-field upload set and the sandbox with no network and no package installation: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview

## Two targets moved inside 90 days

ChatGPT custom GPTs retire 11 Dec 2026. Google replaced Gemini CLI with Antigravity CLI on 18 Jun 2026 for unpaid and Google One users and says Gemini CLI is not optimised for Gemini 4 Argon. Both are still in `targets` because people still run them, and both carry a note in `docs/decisions.md` territory rather than in the code.

## The six portable fields

`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`. claude.ai uploads, the Skills API and `package_skill.py` accept those six and reject anything else with `Unexpected key(s) in SKILL.md frontmatter`. Claude Code itself accepts about twenty fields and ignores the ones it does not know, which is why a skill can pass locally and fail on upload.

We emit only the six, always, for every target. A host-only field is a field we do not need.
