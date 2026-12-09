# The numbers, and where they come from

Read on 9 Dec 2026. Every row is a limit a host enforces or the standard recommends.

| Limit | Value | Consequence | Source |
| --- | --- | --- | --- |
| `description` | 1,024 characters, standard ceiling | our own target is 400 | platform.claude.com agent-skills overview |
| `description` plus `when_to_use` | truncated at 1,536 characters in the Claude Code listing | the tail of a long description never reaches the model | code.claude.com/docs/en/skills |
| preloaded body | 24,000 bytes, Antigravity | truncated from the bottom, top kept, no error | antigravity.google/docs/skills |
| per file read | 800 lines or 46,080 bytes, Antigravity | content past it needs extra reads and is easily missed | antigravity.google/docs/skills |
| recommended body | under 500 lines, standard | ours is the same | antigravity.google/docs/skills |
| all skills, shared | 20,000 tokens, Antigravity, shared with MCP tools | largest evicted first, down to name only | antigravity.google/docs/skills |
| skill list | 2 percent of context, Codex, or 8,000 characters when unknown | descriptions shortened first, then skills dropped | learn.chatgpt.com/docs/build-skills |
| metadata only | about 100 tokens per skill before it triggers | why the description is the whole budget | platform.claude.com agent-skills overview |

## The listing math our validator uses

For each entry: `len(name) + len(description) + len(emitted path) + 3`. Sum across entries and compare with 8,000 characters. Past 8,000 the build fails, past 6,400 it warns. At ten entries averaging 300 characters of description the library still fits in about a third of the budget, which leaves room for the user's own skills.

## Why 400 and not 1,024

1,024 is a ceiling, not a target. A description at the ceiling costs a quarter of the Codex list for one skill, and Antigravity counts every description against a budget it shares with MCP tools. 400 characters holds what, when and when-not with room to spare.
