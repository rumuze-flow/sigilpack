---
name: "threat-model"
description: "Turn a design into threats, decisions and testable controls before code exists. Use for a new feature, a new integration, an auth change, or when someone asks what could go wrong with an architecture."
license: "Apache-2.0"
compatibility: "any model, no code shipped with the entry; no third-party packages; network: no"
metadata:
  sigilpack.version: "0.1.0"
  sigilpack.owner: "rumuze-flow"
  sigilpack.status: "draft"
  sigilpack.runtime: "any model, no code shipped with the entry + 0 packages"
  sigilpack.permissions: "filesystem=read-write network=false exec=1 credentials=0"
  sigilpack.source: "sigilpack/plugins/rumuze-sec-team/skills/threat-model"
  sigilpack.measurement: "unmeasured, no benefit claimed"
  sigilpack.target: "antigravity"
---

# Threat model a design

## Inputs
- The design: a diagram, a design doc, or the routes and models if code already exists.
- What the system holds and who may see it: data classes, tenancy, retention.
- How it authenticates and authorizes, including machine identities and third-party callbacks.
- What it talks to outside itself: APIs, queues, model providers, widgets, webhooks.

## Procedure
1. **Draw the system once.** External entities, processes, data stores, flows, trust boundaries. Number every boundary. *Proof: a boundary list B1..Bn that the rest of the document refers to.*
2. **List assets and the attacker's payoff.** For each store and each privileged action: what is worth stealing, changing or blocking, and who would want it. *Proof: one row per asset, no "N/A".*
3. **Ask what can go wrong, per element, per boundary.** Use `references/stride-questions.md` and answer only the questions that apply to elements that exist. Do not free-associate. *Proof: a threat row for each question that got a real answer.*
4. **Name each threat in a standard's vocabulary** so the fix can be tested later: OWASP Top 10 2025 category (S1), API Top 10 2023 for API surfaces (S3), LLM Top 10 2025 or Agentic Top 10 2026 for model and agent surfaces (S9, S10), and an ATT&CK v20.1 technique where the threat is post-compromise behaviour (S11). *Proof: every row has a category ID.*
5. **Decide per threat: mitigate, accept, transfer, avoid.** Each decision names an owner and a date. Accepting is a decision, not an omission. *Proof: no row without a decision.*
6. **Give every mitigation a control and a test.** Map it to an ASVS 5.0.0 requirement, written as `v5.0.0-<id>` (S2), and state the test that shows it holds: a request, a unit test, a config check. *Proof: every mitigate row has a requirement ID and a runnable test.*
7. **Check the model against itself.** Every boundary has at least one threat. Every asset has a control. Every high-impact threat is either mitigated or has a named owner who accepted it in writing.
8. **Write the re-model triggers** into the document: new trust boundary, new data class, new external integration, auth change, new tool or model for an agent.

## Tools

- `scripts/model_check.py`: checks the shape of the output and reports gaps. Run `python3 scripts/model_check.py --selftest` to prove it works, then point it at your file.

## Done when
- One document holds the diagram, the boundary list, the threat table (asset, threat, category ID, decision, control, test, owner), and the triggers.
- Someone who did not write it can pick any mitigation and run its test without asking a question.

## When it fails
- **No design exists.** Stop and ask for one, or read the code and produce a diagram marked `derived from code, unverified`. Never present a guess as the design.
- **Too big for one pass.** Model one trust boundary, name the ones left uncovered, and say so at the top. A partial model that admits it beats a complete-looking one.
- **The decision belongs to someone else.** Record it as `open` with the question written out. Do not accept risk on another person's behalf.
- **The design is already shipping next week.** Do the model on the two boundaries with the most data movement, and list what was not modelled. Do not compress eight steps into a summary.

## Sources

*All sources read on 2026-12-09; versions are in `SOURCES.md` at the pack root.*

- OWASP Top 10 2025, current release (S1) — https://owasp.org/projects/top-ten — read 2026-12-09
- OWASP Threat Modeling Cheat Sheet, the four questions (S5) — https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html — read 2026-12-09
- OWASP ASVS 5.0.0, published 2025-05-30 (S2) — https://asvs.owasp.org/
- NIST SP 800-218 SSDF 1.1, PW.1 design software to meet security requirements and mitigate security risks (S17) — https://csrc.nist.gov/pubs/sp/800/218/final — published 2022-02
- MITRE ATT&CK v20.1, current since 2026-10-13 (S11) — https://attack.mitre.org/resources/versions/
