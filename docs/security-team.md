# The rumuze-sec-team plugin

Twelve specialists, each one a skill. A security team is not one generalist; it is a set of roles that hand work to each other, and the handoffs are where reviews go wrong. This pack makes the handoffs explicit.

## What the roles are based on

The pack was not built from a list of job titles. It was built from what the published frameworks organise security work into: the OWASP project families (Top 10, ASVS, WSTG, API Top 10, the LLM and Agentic lists, the cheat sheets), the NIST publications (SSDF, CSF 2.0, SP 800-61r3, SP 800-86, SP 800-190), MITRE ATT&CK, CWE and ATLAS, the CIS Controls, and FIRST's CVSS and EPSS. Where two frameworks cover the same work, the skill cites both and does the work once. The full version table, with a URL and the date each source was read, is `plugins/rumuze-sec-team/SOURCES.md`.

`plugins/rumuze-sec-team/NOTES.md` records what was deliberately left out and why: GRC evidence, red teaming, malware analysis, network penetration testing, cryptography design, privacy law, mobile testing, live cloud posture scanning, and forensics as a separate skill.

For a reader who wants the workforce framing, this is our mapping from each skill to the closest role in the NIST Workforce Framework for Cybersecurity (NICE Framework, SP 800-181 Rev. 1, https://www.nist.gov/system/files/documents/2019/11/08/nist.sp_.800-181.pdf, read 2026-12-09). It is our mapping, not the pack's basis, and "closest" means no NICE role fits exactly.

| Skill | Closest NICE role |
| --- | --- |
| `threat-model` | SP-ARC-002 Security Architect |
| `secure-code-review` | SP-DEV-002 Secure Software Assessor |
| `appsec-verify` | SP-DEV-002 Secure Software Assessor |
| `web-pentest` | PR-VAM-001 Vulnerability Assessment Analyst |
| `api-security` | SP-DEV-002 Secure Software Assessor |
| `supply-chain` | AN-TWA-001 Threat/Warning Analyst (closest) |
| `cloud-iac` | SP-ARC-002 Security Architect (closest) |
| `detection-logging` | PR-CDA-001 Cyber Defense Analyst |
| `incident-response` | PR-CIR-001 Cyber Defense Incident Responder |
| `vuln-triage` | PR-VAM-001 Vulnerability Assessment Analyst |
| `ai-agent-security` | SP-ARC-002 Security Architect (closest) |
| `secure-sdlc` | SP-DEV-001 Software Developer |

## The permission posture

The plugin manifest declares the ceiling: read-write on files under `docs/security/` or a path the user names, no credentials, four scripts, and network access that is named rather than implied.

- Seven skills declare no network at all.
- Three make read-only lookups at hosts their entry names: `vuln-triage` (api.first.org, www.cisa.gov, nvd.nist.gov), `supply-chain` (registry.npmjs.org, pypi.org, proxy.golang.org), and `incident-response` only to the systems being contained.
- Two act on a target only inside a scope the user wrote: `web-pentest` and `api-security`.

A skill cannot exceed the ceiling. The validator fails the build if one asks for filesystem, network, exec or credentials the plugin does not grant, and it prints the ceiling comparison for every skill.

## What it does not do

No scanner integration, no SIEM, no cloud credentials, no live target unless the user scopes one, no CVE database of its own. `NOTES.md` says this per skill, and each skill repeats its own limits in its "When it fails" section.

## Checks

```
python3 -m sigilpack validate --plugin rumuze-sec-team
python3 plugins/rumuze-sec-team/check_pack.py
python3 -m sigilpack test
```

Four skills ship a script with a `--selftest`: `threat-model` (model gaps), `vuln-triage` (the priority ladder), `incident-response` (the timeline), `supply-chain` (the component diff). The rest are checked by the validator and the pack check, which verify the contract, the ceilings, the five required sections and the sources.
