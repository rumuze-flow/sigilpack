---
name: "incident-response"
description: "Triage, preserve evidence, contain and review a security incident on NIST SP 800-61r3. Use when an alert fired, a secret leaked, or someone suspects a system is compromised right now."
license: "Apache-2.0"
compatibility: "any model, no code shipped with the entry; no third-party packages; network: yes"
metadata:
  sigilpack.version: "0.1.0"
  sigilpack.owner: "rumuze-flow"
  sigilpack.status: "draft"
  sigilpack.runtime: "any model, no code shipped with the entry + 0 packages"
  sigilpack.permissions: "filesystem=read-write network=true exec=1 credentials=0"
  sigilpack.source: "sigilpack/plugins/rumuze-sec-team/skills/incident-response"
  sigilpack.measurement: "unmeasured, no benefit claimed"
  sigilpack.target: "antigravity"
---

# Incident response

Speed matters, and so does not destroying the evidence that tells you what happened. The two pull against each other; this procedure orders them.

## Inputs
- The alert or report, with its timestamp and source.
- What the affected system does, who owns it, and what data it holds.
- Who has authority to contain (isolate, revoke, block, shut down) and who must be told.
- Any regulatory or contractual clock that starts when a breach is confirmed.

## Procedure
1. **Triage and declare a severity** using `references/severity-and-evidence.md`. Declaring is cheap; un-declaring is cheap too. Sitting on an undeclared incident is not. *Proof: a severity level, a timestamp, and who declared it.*
2. **Preserve before you change state.** Capture the evidence in order of volatility: memory and running processes, network connections, then disk artefacts, then logs held elsewhere. Hash what you collect and record who has it. *Proof: a hash per artefact and a custody line.*
3. **Establish the timeline** from existing logs: first suspicious event, first detection, actions taken. Fill gaps with evidence, and mark gaps as gaps. *Proof: a timestamped timeline with a source per entry.*
4. **Contain with the least destructive action that works**, in this order: revoke the credential, block the path, isolate the host, rebuild. Record every action with a timestamp and who approved it. *Proof: an action log.*
5. **Eradicate and recover**: remove the access, patch the entry point, restore from a known-good source, and watch for the attacker returning to the same door. *Proof: the change that closed the entry point, and the monitoring that would catch a repeat.*
6. **Communicate on the clock the severity set**: who, when, with what. Tell the truth about what is known and what is not; never speculate in a channel that will be quoted later.
7. **Review without blame, with dates**: what would have detected this sooner, what would have contained it faster, and what changed so the next one is shorter. Each item gets an owner and a date. *Proof: the review with owned actions.*

## Tools

- `scripts/timeline.py`: checks the shape of the output and reports gaps. Run `python3 scripts/timeline.py --selftest` to prove it works, then point it at your file.

## Done when
- The timeline covers first event to containment, with sources.
- Evidence is hashed, stored and accounted for.
- Every containment action has a timestamp and an approver.
- The review has owned actions with dates, not conclusions.

## When it fails
- **No authority to contain.** Escalate immediately with the options ranked by damage, and the cost of waiting. Do not contain on your own initiative; do not let the delay go unrecorded either.
- **The system is live and losing money.** Say what containment costs in business terms, get the decision, and act on it. Preserving evidence does not outrank an active data leak when the owner says so.
- **Evidence is being destroyed by the responders.** Say it once, clearly, and log that you said it. Then continue with what remains.
- **You are asked to keep it quiet.** Refuse to omit the incident from the record; route the disclosure decision to whoever owns it. A quiet incident is how the second one gets worse.
- **It is not an incident.** Say so with the evidence, and hand it back as a false positive. Do not stretch a severity to look diligent.

## Sources

*All sources read on 2026-12-09; versions are in `SOURCES.md` at the pack root.*

- NIST SP 800-61r3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management, published 2025-04-03 (S15) — https://csrc.nist.gov/pubs/sp/800/61/r3/final — read 2026-12-09
- NIST SP 800-86, Guide to Integrating Forensic Techniques into Incident Response (S16) — https://csrc.nist.gov/pubs/sp/800/86/final
- NIST Cybersecurity Framework 2.0, Govern/Respond/Recover functions (S14) — https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final
- MITRE ATT&CK v20.1, for naming what the attacker did (S11) — https://attack.mitre.org/resources/versions/
