---
name: "vuln-triage"
description: "Decide what to fix first using CVSS v4.0, EPSS and the KEV catalog instead of a raw score list. Use on scanner output, a CVE list, a dependency alert, or when someone asks what to patch this week."
license: "Apache-2.0"
compatibility: "any model, no code shipped with the entry; no third-party packages; network: yes"
metadata:
  sigilpack.version: "0.1.0"
  sigilpack.owner: "rumuze-flow"
  sigilpack.status: "draft"
  sigilpack.runtime: "any model, no code shipped with the entry + 0 packages"
  sigilpack.permissions: "filesystem=read-write network=true exec=1 credentials=0"
  sigilpack.source: "sigilpack/plugins/rumuze-sec-team/skills/vuln-triage"
  sigilpack.measurement: "unmeasured, no benefit claimed"
  sigilpack.target: "antigravity"
---

# Vulnerability triage

A scanner produces findings, not priorities. Three signals decide priority: is it being exploited (KEV), is it likely to be exploited (EPSS), and does it matter here (exposure and asset value).

## Inputs
- The findings: scanner output, a CVE list, dependency alerts, or a bug report.
- The asset inventory: what the affected thing is, whether it is internet-facing, what data it holds, and who depends on it.
- Compensating controls that are actually in place, not planned.

## Procedure
1. **Deduplicate and confirm.** Same CVE across many hosts is one decision, many actions. Confirm the version is actually affected; scanners report the version they see, not always the version that runs. *Proof: the confirmed version per finding.*
2. **Enrich each CVE**: in KEV (exploited in the wild), EPSS score for the next 30 days, public exploit code, and the vendor's own severity. *Proof: the three numbers per CVE, with the date they were read.*
3. **Score with CVSS v4.0** and keep the vector string. Use base plus threat where exploit maturity is known; a score without a vector cannot be argued with, which is why people stop reading them. *Proof: a vector per finding.*
4. **Apply the decision rule, in this order**: KEV and reachable → fix now, out of band. EPSS above roughly 0.1 with internet exposure → this cycle. Critical asset and no compensating control → this cycle regardless of score. Everything else → scheduled, with a date. *Proof: a decision per finding, from the rule, not from the number.*
5. **Check whether the flaw is reachable at all** in this deployment: the vulnerable function called, the feature enabled, the parser exposed. Reachability outranks score, and it is the step that removes most of the noise.
6. **Check compensating controls that exist**, and say which layer holds: WAF rule, network segmentation, disabled feature, upstream authentication. A compensating control with no owner and no test is not one.
7. **Set an SLA per severity** and record the owner: fix now (24h), this cycle (7d), scheduled (30d), accept with a review date. *Proof: a date and a name per finding.*
8. **Write the triage table** and the one-line reason for each deferral, so the next person can disagree with the reasoning rather than redo the work.

## Tools

- `scripts/priority.py`: checks the shape of the output and reports gaps. Run `python3 scripts/priority.py --selftest` to prove it works, then point it at your file.

## Done when
- Every finding has a decision, an SLA date, an owner, and the evidence for the decision.
- Deferred items say why they were deferred and what would change the answer.
- Nothing is closed as "accepted risk" without a name and a review date.

## When it fails
- **No asset inventory.** Mark priority provisional and say why. A CVSS 9.8 on a host nobody knows is not a priority, it is a question.
- **Network lookups fail.** Say the enrichment is unverified and triage on reachability and exposure alone. Never invent an EPSS score or a KEV status.
- **The scanner output is enormous.** Group by CVE and by asset class, decide the groups, then break out the exceptions. Do not page through four thousand rows one at a time.
- **Someone wants every critical closed this week.** Show what that displaces: the list of KEV items and exposed assets that will wait. Let them choose with the trade-off visible.
- **A finding is disputed by the team that owns the code.** Keep it open with the evidence and route the disagreement to whoever owns risk. Do not close it to keep the list short.

## Sources

*All sources read on 2026-12-09; versions are in `SOURCES.md` at the pack root.*

- FIRST CVSS v4.0, base, threat and environmental scoring (S22) — https://www.first.org/cvss/v4-0/ — read 2026-12-09
- FIRST EPSS, 30-day exploitation probability per CVE (S23) — https://www.first.org/epss/
- CISA Known Exploited Vulnerabilities catalog (S24) — https://www.cisa.gov/known-exploited-vulnerabilities-catalog
- CWE Top 25 2025, for the weakness class behind a CVE (S13) — https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25
