# Run record: anthropic/pdf

```
run: 2026-12-09-anthropic-pdf
protocol: external-skill-study
protocol-format: 1
skill: pdf
vendor: anthropic
source: https://github.com/anthropics/skills/tree/main/skills/pdf
source-revision: 1780c5e5a552fd4d1c9d6a7b0cab26b0c2bef064
read-on: 2026-12-09
licence: Apache-2.0 (skills/pdf/LICENSE.txt, 11357 bytes)
decision: emit
```

## What it does

Teaches a model to read, extract from, merge, split, rotate, fill, encrypt and OCR PDF files. The body is a 315 line operations guide with inline Python for five libraries, two reference files for advanced and form work, and eight small scripts for the steps where prose is the wrong tool.

## Format and fields

Frontmatter is three fields: `name: pdf`, `description` (437 characters), `license: Complete terms in LICENSE.txt`. All three are portable. No host-only field, and no `compatibility` field even though the body needs five third-party packages. That absence is the whole finding.

## Packaging

Ships as a Claude Code plugin skill. `.claude-plugin/marketplace.json` defines plugin `document-skills` listing `./skills/pdf` beside `xlsx`, `docx` and `pptx`. There is no `plugin.json` inside the skill directory and no second manifest of any kind.

## Discovery and install

Claude Code reads it as a plugin skill or from `.claude/skills/pdf/SKILL.md`. The six-field upload path accepts the frontmatter unchanged, so claude.ai and the Skills API take it as is. Codex and Antigravity would read the same folder at `.agents/skills/pdf/` and `skills/pdf/`. The folder is portable; nothing in it says what it needs.

## Limits

Body 8,058 bytes against the 24,000 preload ceiling, 315 lines against 800. Largest reference 16,724 bytes, under 46,080. Description 437 characters, under the 1,024 standard and 37 characters over our own 400 target. Listing cost stays far under 8,000 characters. Every published ceiling passes.

## Runtime

Needs `python3`, and the body imports `pypdf`, `pdfplumber`, `pandas` and `reportlab`, with `pdf2image` plus `pytesseract` and poppler for the OCR path (line 235 carries `pip install pytesseract pdf2image` in a comment). Network: not needed. Credentials: none. Filesystem: reads the input PDF, writes outputs.

None of this is declared anywhere a host reads. On Anthropic's own sandbox the packages are preinstalled and installation is impossible, so the skill works exactly where it was written and fails at the first import anywhere the packages are missing, with no line in the file to explain why.

## Portability

- claude-code: unchanged. Ships in their marketplace and the API sandbox preinstalls the packages.
- codex: rewrite. The folder loads, then breaks at the first import on any machine without the five packages. The change is one runtime block at the top.
- antigravity: rewrite. Same runtime seam, plus its sandbox has to be told what to preinstall.
- gemini-cli: rewrite. Same runtime seam.
- agents: rewrite. Same runtime seam. A reader gets instructions that cannot run.

One seam, four rewrites, and the seam is a declaration rather than a line of content.

## Worth learning

Routing by operation: the description enumerates every verb the skill handles, so a match is broad and specific at once. Progressive disclosure by path: two reference files for the long material, eight single-purpose scripts instead of one big tool, and a validation-image loop for form filling that gives the model a way to see whether its own output is right.

## What we would build

`skills/pdf-documents/` in this repo. Same operations, in our own words, with the runtime block and the permissions the source lacks, the long tables moved to `references/`, the eight scripts collapsed into one CLI that fails with a clear message when a package is missing, a description under 400 characters, and a check that skips cleanly where the packages are absent instead of pretending to pass.

## Evidence

- `SKILL.md` 8,058 bytes, 315 lines, description 437 characters, frontmatter name/description/license: https://raw.githubusercontent.com/anthropics/skills/main/skills/pdf/SKILL.md (read 2026-12-09)
- Directory listing, file sizes, `scripts/` contents: https://api.github.com/repos/anthropics/skills/contents/skills/pdf (read 2026-12-09)
- Plugin `document-skills` lists `./skills/pdf`: https://raw.githubusercontent.com/anthropics/skills/main/.claude-plugin/marketplace.json (read 2026-12-09)
- Apache-2.0, 11,357 bytes: https://raw.githubusercontent.com/anthropics/skills/main/skills/pdf/LICENSE.txt (read 2026-12-09)
- Revision of the last commit touching this path: https://api.github.com/repos/anthropics/skills/commits?path=skills/pdf (read 2026-12-09)
- Sandbox has no network access and no runtime package installation: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview (read 2026-12-09)
- Six-field upload set and the hard error on any other field: https://code.claude.com/docs/en/skills (read 2026-12-09)
- Antigravity ceilings, 24,000 byte preload and 800 line per-read: https://antigravity.google/docs/skills/ (read 2026-12-09)
- Codex reads `.agents/skills` and budgets the list at 2 percent: https://learn.chatgpt.com/docs/build-skills (read 2026-12-09)
