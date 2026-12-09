---
name: "detection-logging"
description: "Check whether an attack on this system would be logged, alerted and retained. Use when someone asks \"would we see it\", before an incident review, or when logging is being changed."
license: "Apache-2.0"
compatibility: "any model, no code shipped with the entry; no third-party packages; network: no"
metadata:
  sigilpack.version: "0.1.0"
  sigilpack.owner: "rumuze-flow"
  sigilpack.status: "draft"
  sigilpack.runtime: "any model, no code shipped with the entry + 0 packages"
  sigilpack.permissions: "filesystem=read-write network=false exec=0 credentials=0"
  sigilpack.source: "sigilpack/plugins/rumuze-sec-team/skills/detection-logging"
  sigilpack.measurement: "unmeasured, no benefit claimed"
  sigilpack.target: "antigravity"
---

# Detection and logging review

A09:2025 is about logging and alerting failures, and the failure that matters is not "no logs": it is logs nobody reads, alerts nobody trusts, and the one event that would have shown the attack missing from both.

## Inputs
- The threat model or the list of behaviours that would matter here. Without one, start from the ATT&CK techniques that fit this system's exposure.
- Logging configuration and a sample of real log lines (redacted by the user, not by you).
- Alert rules, their thresholds, and who receives them.
- Retention, storage location, and who can delete or edit logs.

## Procedure
1. **Pick the events that would matter**, from the threat model or from ATT&CK v20.1 techniques for this exposure (valid accounts, public-facing exploitation, credential access, exfiltration over web service). *Proof: an event list, each mapped to a technique ID.*
2. **Check each event is actually logged**, with the fields needed to investigate: who, what, when, from where, outcome, correlation id, and the object affected. *Proof: a real log line per event, or a gap.*
3. **Check the alert exists and fires.** Take one rule and test it: replay a sample event, or read the rule against a real line. A rule that has never fired is a hypothesis. *Proof: the test, and its result.*
4. **Check the failure modes**: is authentication failure logged for the credential path that matters, is authorization denial logged, is the log written before the action completes, and can an attacker who gets code execution edit the log? *Proof: config or code line for each.*
5. **Check retention against the response time you claim.** If investigation takes two weeks, thirty days of retention is a gap. *Proof: the retention setting and the incident-response expectation.*
6. **Check what must not be logged**: passwords, tokens, session ids, full card numbers, personal data, prompt and completion bodies where they contain user data. *Proof: a sample scan of the log output, with hits.*
7. **Write the gap list as rules to build**, not as wishes: for each gap, the data source, the field, the condition, the response, and the false-positive expectation. A Sigma rule is a good interchange format for the condition. *Proof: one written rule per high-priority gap.*
8. **State coverage honestly**: tactic or technique, data source present, rule present, tested or not. *Proof: the coverage table, with "untested" allowed.*

## Done when
- Every event in step 1 has a log verdict and an alert verdict.
- At least one alert has been tested, so the pipeline is known to work at all.
- The coverage table names what is not covered, rather than implying full visibility.

## When it fails
- **No access to logs or the SIEM.** Produce the event and field specification, and mark every coverage cell untested. This is still useful: it is the requirement the logging team builds to.
- **Logs are not centralised.** That is the finding. Local logs on a compromised host are evidence the attacker can delete.
- **Nobody owns the alerts.** Say so. Detection without a responder is monitoring theatre.
- **You are asked to prove the system is "monitored".** Give the coverage table. "Monitored" is not a claim anyone can check, and the table is.

## Sources

*All sources read on 2026-12-09; versions are in `SOURCES.md` at the pack root.*

- OWASP Top 10 2025, A09 Security Logging and Alerting Failures (S1) — https://owasp.org/projects/top-ten — read 2026-12-09
- MITRE ATT&CK v20.1, techniques and data sources (S11) — https://attack.mitre.org/resources/versions/ — current since 2026-10-13
- NIST Cybersecurity Framework 2.0, the Detect and Respond functions as the vocabulary for the report (S14) — https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final
- SigmaHQ rule repository, for rule format (S27) — https://github.com/SigmaHQ/sigma
