# Run record: anthropic/skill-creator

```
run: 2026-12-09-anthropic-skill-creator
protocol: external-skill-study
protocol-format: 1
skill: skill-creator
vendor: anthropic
source: https://github.com/anthropics/skills/tree/main/skills/skill-creator
source-revision: b9e19e6f44773509fbdd7001d77ff41a49a486c1
read-on: 2026-12-09
licence: Apache-2.0 (skills/skill-creator/LICENSE.txt, 11345 bytes)
decision: build
```

## What it does

Authors new skills and improves existing ones. It interviews the user, writes the skill, then runs an evaluation loop: spawn every test run with the skill and without it in the same turn, draft assertions while those runs are in flight, grade and aggregate the results, and review them in a local viewer. It also optimises the description for triggering and offers a blind A/B comparison between two versions.

## Format and fields

Frontmatter is two fields: `name: skill-creator` and a 319 character `description`. There is a `LICENSE.txt` in the directory and no `license` field in the frontmatter, so a copy that keeps only `SKILL.md` loses its licence provenance. Body is 33,168 bytes and 486 lines. It contains `## Claude.ai-specific instructions` and `## Cowork-Specific Instructions` sections inside a file that every other host reads as if those sections applied to it.

## Packaging

Ships in the `example-skills` plugin of `.claude-plugin/marketplace.json`. The directory also carries `agents/` (three subagent prompts: analyzer, comparator, grader), `assets/eval_review.html`, `eval-viewer/` (a 44,998 byte viewer and its generator), `references/schemas.md` at 12,061 bytes and nine scripts totalling about 63 KB. The tree is roughly 200 KB.

## Discovery and install

Same as any plugin skill: Claude Code reads it from the plugin or from `.claude/skills/skill-creator/`. The `agents/` directory is a Claude Code concept with no equivalent in Codex, Antigravity or Gemini, so those three would load the skill and silently lack a third of its procedure. The six-field upload path accepts the frontmatter.

## Limits

Body 33,168 bytes against the 24,000 byte preload ceiling: fails. Antigravity truncates from the bottom and keeps the top, so everything from `## Improving the skill` onward, roughly the last third of the file including the eval workflow, disappears with no error. 486 lines passes the 800 line per-read ceiling. `viewer.html` at 44,998 bytes passes 46,080 with 1 KB to spare. Description 319 characters passes every limit.

## Runtime

Needs `python3`. Scripts generate HTML reports and read run artifacts, so it writes files. No third-party Python packages are declared and no network call is documented. It is the only entry studied tonight that fits every runtime without a declaration, and the only one that fails a size ceiling instead.

## Portability

- claude-code: unchanged. It is written for this host, down to the subagent prompts.
- codex: rewrite. The two host-specific sections and the `agents/` dependency have no meaning there, and a reader cannot tell which paragraphs apply to it.
- antigravity: rewrite. The body is truncated at 24,000 bytes from the bottom, so the eval loop is gone before the model sees it. The fix is splitting the body into references.
- gemini-cli: rewrite. Same truncation and same host-specific sections.
- agents: rewrite. Same, and worse: nothing in the file marks which parts are host-bound.

## Worth learning

The eval loop is the technique. A skill ships with a way to measure itself: baseline and treatment runs in the same turn, assertions drafted before results land so they are not fitted to the output, aggregation, and a viewer for a human to grade. Plus description optimisation as a separate pass with its own script. We do not have anything like this, and it is the difference between a library of prompts and a library that can show its entries work.

## What we would build

`skills/skill-authoring/`. The authoring discipline in about 90 lines: what a skill is, the description formula, progressive disclosure, the permission block, the check. The numbers move to `references/budgets.md`, the field matrix to `references/field-matrix.md`. No host-specific sections anywhere. The eval loop is named in a reference as the technique to adopt next, with its four steps in our own words, rather than reimplemented tonight. Build rather than emit because the body fails a ceiling that matters and because the technique is ours to state cleanly.

## Evidence

- `SKILL.md` 33,168 bytes, 486 lines, description 319 characters, frontmatter name/description only: https://raw.githubusercontent.com/anthropics/skills/main/skills/skill-creator/SKILL.md (read 2026-12-09)
- Directory listing and sizes for `references/`, `scripts/`, `agents/`, `assets/`, `eval-viewer/`: https://api.github.com/repos/anthropics/skills/contents/skills/skill-creator (read 2026-12-09)
- Plugin `example-skills` lists `./skills/skill-creator`: https://raw.githubusercontent.com/anthropics/skills/main/.claude-plugin/marketplace.json (read 2026-12-09)
- Apache-2.0, 11,345 bytes: https://api.github.com/repos/anthropics/skills/contents/skills/skill-creator (read 2026-12-09)
- Revision of the last commit touching this path: https://api.github.com/repos/anthropics/skills/commits?path=skills/skill-creator (read 2026-12-09)
- Preload truncation at 24,000 bytes from the bottom, 800 lines per read, 46,080 bytes per read: https://antigravity.google/docs/skills/ (read 2026-12-09)
- Codex `.agents/skills` discovery and the 2 percent list budget: https://learn.chatgpt.com/docs/build-skills (read 2026-12-09)
- Six portable fields for upload and API: https://code.claude.com/docs/en/skills (read 2026-12-09)
