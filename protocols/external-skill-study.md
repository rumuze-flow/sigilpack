# external-skill-study

The procedure we run on someone else's skill before we decide whether it changes what we ship. Written in the Crewloom protocol format, because a procedure we ask other people to trust should be readable by a parser.

```
name: external-skill-study
format: 1
status: active
trigger: a strong external skill, plugin or agent procedure is found, or someone proposes building our own version of one, and we need to know whether it changes what this library ships
steps:
  1. Fix the subject: record the vendor, the source URL, the revision actually read (commit sha, or "main at date" when no sha is available) and the licence file with its byte size. A run with no revision is not a run.
  2. Read the skill as a file tree, not as prose: list every file with its byte size, and record the byte size and line count of the main skill file.
  3. Extract the frontmatter as a field list and mark each field portable or host-only. Portable means one of name, description, license, compatibility, metadata, allowed-tools. Anything else is host-only: another host strips it or rejects the whole file.
  4. Name the packaging it ships in: the manifest file, the marketplace catalog, the component directories. If there is none, record none.
  5. Record the documented discovery path and scan depth for each host that reads it. Cite the page. Do not infer a path from where the folder happens to sit.
  6. Test it against the published ceilings and record pass or fail for each number: description 1,024 characters, preloaded body 24,000 bytes, 800 lines or 46,080 bytes per file read, and the 2 percent skill-list budget Codex applies to the whole installed set.
  7. Record what it needs in order to run: interpreter, third-party packages, system binaries, network, filesystem writes, credentials, MCP servers. Record "none" where none is needed, because "none" is a finding.
  8. Write one portability verdict for each of the five targets: unchanged (loads at the documented path with no edit and its declared needs are met there), rewrite (loads only after a change to its own files), blocked (cannot load). Name the seam for every rewrite or blocked.
  9. Separate the technique from the text: state in two sentences what it does that we do not, without quoting its instructions. A paraphrase that keeps the structure is the only thing we may carry forward.
  10. Take exactly one decision: adopt (ship theirs, licence permitting), emit (package theirs for our targets), build (write our own), skip (not worth it). Build requires all four of: a portable core, a technique this library does not already have, a target that can receive it, and a check that proves the result.
  11. Stop. Once the decision is recorded the skill is closed for this run. New evidence opens a new run id. A run that has not decided after these eleven steps is recorded blocked, not extended.
exit: runs/<run-id>.md exists, holds the header fields and the ten sections this protocol names, and ends in exactly one decision from adopt, emit, build, skip with the rule that forced it; python3 tools/check_run_record.py runs/ exits 0.
on_failure: stop at the failing step, record the run as blocked with the step number and the evidence that is missing, never carry a blocked run into a build decision, and report it to the maintainer with the run id. Two blocked runs on the same skill close it as skip until new evidence arrives.
enforced_by: CI: validate.yml / run-records
owner: protocols/external-skill-study.md
check: python3 tools/check_run_record.py runs/
```

## Why it sits on the emitter, not beside it

Steps 3, 4, 6 and 8 are the validator's matrix done by hand: field portability, package shape, the size ceilings, one verdict per target. Running them manually on someone else's skill is the cheapest way to find out whether they are the right checks. A check that turns out to be unanswerable by hand is a check `tools/validate.py` should not ship.

## The ten sections of a run record

A run record is a file at `runs/<date>-<vendor>-<skill>.md`. Header keys first, then these sections, in this order. `tools/check_run_record.py` enforces presence and shape, not judgement.

1. `## What it does`
2. `## Format and fields`
3. `## Packaging`
4. `## Discovery and install`
5. `## Limits`
6. `## Runtime`
7. `## Portability` (five bullets, one per target, each opening with a verdict)
8. `## Worth learning`
9. `## What we would build`
10. `## Evidence` (every claim carries a URL and the date it was read)

Header keys: `run`, `protocol`, `skill`, `vendor`, `source`, `source-revision`, `read-on`, `licence`, `decision`.

## Where research becomes a build decision

Step 10 is the only exit. It is a closed set of four values, and the record must name the rule that forced the one chosen. `build` is the expensive one, so it carries four conditions that must all hold at once. If three hold and one does not, the honest decision is `emit` (package theirs, add what it lacks) or `skip`, and the record says which condition was missing.

A run that reaches step 11 without a decision is `blocked`. It is not resumed; new evidence starts a new run id with its own record.

## Status

`status: active`, `enforced_by: CI: validate.yml / run-records`. The first CI run on commit `7f16c4f` completed green: it ran `tools/validate.py`, `tools/emit.py --check` and `tools/check_run_record.py runs/` on every push. That is the point at which the check stopped being advisory.

Two things are still not enforced, and the record should not imply otherwise: CI reports a failure but does not block a merge without branch protection, and the validator reads the contract rather than the body, so a body that contradicts its own permissions still passes.

## One pass, condensed

`anthropic/pdf`, 9 Dec 2026, full record at `runs/2026-12-09-anthropic-pdf.md`.

| Step | Result |
| --- | --- |
| 1 | `anthropics/skills`, revision `1780c5e`, Apache-2.0, `LICENSE.txt` 11,357 bytes |
| 2 | `SKILL.md` 8,058 bytes, 315 lines, plus `REFERENCE.md` 16,724, `FORMS.md` 11,857, eight scripts |
| 3 | `name`, `description` (437 chars), `license`. All three portable, no host-only field |
| 4 | `.claude-plugin/marketplace.json`, plugin `document-skills`, four skills |
| 5 | Claude Code plugin or `.claude/skills/pdf/`; the six-field upload set accepts it |
| 6 | Every ceiling passes. The content is not the problem |
| 7 | Needs `pypdf`, `pdfplumber`, `pandas`, `reportlab`, `pdf2image`, plus `pytesseract` and poppler for OCR. Declares none of them |
| 8 | `claude-code` unchanged. The other four: rewrite, and the change is the same block, a runtime declaration |
| 9 | The technique is routing by operation in the description, plus progressive disclosure into two references and eight single-purpose scripts |
| 10 | `emit`: ship their content with the runtime block and permissions they lack |
| 11 | Closed |
