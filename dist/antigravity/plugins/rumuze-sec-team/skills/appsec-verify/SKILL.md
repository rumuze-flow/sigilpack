---
name: "appsec-verify"
description: "Verify an application against ASVS 5.0.0 at a chosen level, with evidence for every requirement. Use when someone asks how secure an app is, whether it meets a level, or what stands between it and an audit."
license: "Apache-2.0"
compatibility: "any model, no code shipped with the entry; no third-party packages; network: no"
metadata:
  sigilpack.version: "0.1.0"
  sigilpack.owner: "rumuze-flow"
  sigilpack.status: "draft"
  sigilpack.runtime: "any model, no code shipped with the entry + 0 packages"
  sigilpack.permissions: "filesystem=read-write network=false exec=0 credentials=0"
  sigilpack.source: "sigilpack/plugins/rumuze-sec-team/skills/appsec-verify"
  sigilpack.measurement: "unmeasured, no benefit claimed"
  sigilpack.target: "antigravity"
---

# ASVS verification

ASVS is a verification standard: it asks what you can show, not what you intended. The whole skill is built on that one distinction.

## Inputs
- The scope: which application, which interfaces, which user roles. Out of scope must be written down.
- The level: L1 (baseline, all applications), L2 (sensitive data or business logic), L3 (critical). Pick it with the owner, in writing.
- Evidence access: the repository, the config, and ideally a running instance with test accounts in at least two roles.
- Any previous report, so you do not re-verify what already has evidence.

## Procedure
1. **Fix the scope and the level** in one paragraph, before any verification. *Proof: the paragraph, with the owner's name on the level decision.*
2. **Get the requirement set from the release, not from memory.** The current release is 5.0.0 (published 2025-05-30); take its published requirement list, do not reconstruct chapter names or requirement IDs from recall. *Proof: the version tag and where the list came from.*
3. **Build the worksheet** from `references/asvs-worksheet.md`: one row per applicable requirement, with columns for status, evidence, and owner. *Proof: the row count matches the requirements in scope.*
4. **Verify chapter by chapter, collecting evidence as you go.** Each requirement gets exactly one status: pass, fail, not-applicable, or not-verified. A pass needs an artefact: a file and line, a config snippet, a request and response, a test result. *Proof: no pass without a pointer to its evidence.*
5. **Do not convert "not verified" into "pass".** No runtime access means authentication, session and access-control requirements are not-verified, not compliant. This is the most common way an ASVS report becomes fiction.
6. **Write the gaps as findings**, each with the requirement ID in `v5.0.0-<id>` form, the exploit path in one sentence, and the fix. Order by exploitability, not by chapter number.
7. **Re-verify what was fixed**, with the same evidence standard, and date the re-check.

## Done when
- Every requirement in scope has one of the four statuses and, where it passed, a pointer to its evidence.
- Every fail has an exploit path and a fix; every not-verified says what access would settle it.
- The report states the level, the scope, the version and the date, so a later reader can tell whether it still holds.

## When it fails
- **No runtime access.** Verify what static evidence can support, mark the rest not-verified, and list the access needed. Say plainly that the result is not an ASVS certification.
- **The level is being chosen to fit the result.** Say so and stop. The level follows the data and the risk, not the score someone wants.
- **Requirements conflict with the architecture** (e.g. stateless tokens vs a session requirement): record the conflict as an open decision with the owner. Do not silently mark it not-applicable.
- **The app is a moving target** (daily deploys): pin the report to a commit or image digest, and say that it describes that revision only.
- **Someone asks for a pass/fail grade.** Give the four statuses and the gap list. A single percentage hides exactly the requirements that matter.

## Sources

*All sources read on 2026-12-09; versions are in `SOURCES.md` at the pack root.*

- OWASP ASVS 5.0.0, published 2025-05-30 (S2) — https://asvs.owasp.org/ — requirement IDs written as `v5.0.0-<id>` per the standard's own guidance
- OWASP SAMM, for placing the result in a maturity conversation, not for scoring it (S8) — https://owasp.org/www-project-samm/
- OWASP Top 10 2025, for explaining a gap to a non-specialist (S1) — https://owasp.org/projects/top-ten
- NIST SP 800-218 SSDF 1.1, PW.7 and PW.8 (review and test code) (S17) — https://csrc.nist.gov/pubs/sp/800/218/final
