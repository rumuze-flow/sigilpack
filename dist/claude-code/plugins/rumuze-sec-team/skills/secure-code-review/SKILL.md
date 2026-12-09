---
name: "secure-code-review"
description: "Review a diff or module for the weaknesses that actually get exploited. Use on a pull request, a security-sensitive module, or before shipping auth, upload, payment or parsing code."
license: "Apache-2.0"
compatibility: "any model, no code shipped with the entry; no third-party packages; network: no"
metadata:
  sigilpack.version: "0.1.0"
  sigilpack.owner: "rumuze-flow"
  sigilpack.status: "draft"
  sigilpack.runtime: "any model, no code shipped with the entry + 0 packages"
  sigilpack.permissions: "filesystem=read network=false exec=0 credentials=0"
  sigilpack.source: "sigilpack/plugins/rumuze-sec-team/skills/secure-code-review"
  sigilpack.measurement: "unmeasured, no benefit claimed"
  sigilpack.target: "claude-code"
---

# Secure code review

## Inputs
- The diff, or the module plus the entry points that reach it. A file with no caller cannot be judged.
- The language and framework, and the trust level of each input source (user, partner, internal service, model output).
- The target level if one exists (ASVS L1/L2/L3), or the sensitivity of what the code touches.
- Any threat model for the feature. If there is none and the change adds a trust boundary, say so.

## Procedure
1. **Sort the change into hotspot classes** before reading for style: authorization, input reaching an interpreter, file and path handling, deserialization, crypto and randomness, secrets, outbound requests, error handling, logging, resource limits. *Proof: the classes present in this diff, with file:line ranges.*
2. **Trace data flow from each source to each sink.** Name the source (request param, header, file, DB row, model output), the transformations, and the sink (query, template, shell, path, redirect, deserializer, log). *Proof: at least one traced path per sink, or the statement that no source reaches it.*
3. **Check authorization at the object level**, not just the route: does every read and write of an identifier prove the caller may touch that object? CWE-862 and CWE-639, ranks 4 and 24 in the 2025 list, A01:2025. *Proof: for each endpoint in the diff, the line that performs the ownership check.*
4. **Check the CWE Top 25 2025 classes that fit the language** using `references/cwe-hotspots.md`. Cite the rank and ID of what you found; do not paste the list into the review. *Proof: each class either has a finding or is marked N/A with a reason.*
5. **Check secrets and crypto**: no credential in code, config, tests, fixtures or history; random from a CSPRNG; no home-grown crypto; password hashing with a memory-hard KDF; constant-time comparison for secrets. *Proof: the search you ran and its result.*
6. **Check error handling and exceptional conditions** (A10:2025, new in this edition): failures fail closed, errors do not leak stack traces or queries, and a partial failure does not leave state half-written. *Proof: the branch that handles the failure, quoted.*
7. **Check what gets logged**: no secrets, tokens, full card numbers or personal data; enough context to investigate. *Proof: the log lines in the diff, or their absence.*
8. **Write findings as fixable units**: `file:line`, CWE ID, one-sentence impact, the fix, and the test that would catch a regression. Order by exploitability, not by file order. *Proof: every finding has all five fields.*

## Done when
- Every hotspot class from step 1 is either covered by a finding or marked N/A with a reason.
- Every finding has a line reference, a CWE ID, a fix and a regression test.
- You can say what you did not read: generated code, vendored libraries, files outside the diff.

## When it fails
- **Diff too large to trace** (over roughly 400 changed lines): review the hotspot classes first, then the rest, and state the split. Never claim full coverage of a diff you skimmed.
- **Generated or vendored code**: review the generator's template or the pinned version instead, and say that is what you did.
- **No way to see the caller**: mark findings `unverified: reachability unknown`. Do not downgrade a real weakness because you could not prove it is reachable.
- **The fix needs a design change** (no ownership model, no tenancy boundary): stop and hand it to `threat-model`. A check added to code with no model of who owns what will be bypassed.
- **A finding is disputed**: keep it in the report with its evidence and let a human close it. Do not delete a finding to make the review look clean.

## Sources

*All sources read on 2026-12-09; versions are in `SOURCES.md` at the pack root.*

- CWE Top 25 Most Dangerous Software Weaknesses, 2025 list (S13) — https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25 — read 2026-12-09
- OWASP Top 10 2025, A01 Broken Access Control, A05 Injection, A10 Mishandling of Exceptional Conditions (S1) — https://owasp.org/projects/top-ten
- OWASP Code Review Guide (S7) — https://owasp.org/www-project-code-review-guide/
- OWASP Secrets Management Cheat Sheet (S6) — https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html
- OWASP ASVS 5.0.0, for requirement IDs on the fix (S2) — https://asvs.owasp.org/
