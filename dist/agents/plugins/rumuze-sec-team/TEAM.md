# rumuze-sec-team

A security team as skills: twelve specialisations, each a short procedure with a proof, a failure path and the framework version it works to. Built from what OWASP, NIST, MITRE, CIS and FIRST organise security work into.

| Skill | What it does |
| --- | --- |
| `threat-model` | Turn a design into threats, decisions and testable controls before code exists |
| `secure-code-review` | Review a diff or module for the weaknesses that actually get exploited |
| `appsec-verify` | Verify an application against ASVS 5 |
| `web-pentest` | Plan and run manual web application tests from OWASP WSTG v4 |
| `api-security` | Test an API against the OWASP API Security Top 10 2023, object-level authorization first |
| `supply-chain` | Check dependencies, build and release integrity against OWASP A03:2025, the NIST SSDF and SLSA v1 |
| `cloud-iac` | Review infrastructure as code and container images for exposure, identity and baseline drift |
| `detection-logging` | Check whether an attack on this system would be logged, alerted and retained |
| `incident-response` | Triage, preserve evidence, contain and review a security incident on NIST SP 800-61r3 |
| `vuln-triage` | Decide what to fix first using CVSS v4 |
| `ai-agent-security` | Review an LLM or agent system for prompt injection, tool misuse, excessive agency and data leakage |
| `secure-sdlc` | Put security gates into a delivery pipeline and prove each one can fail: pick the few that pay, define the evidence each produces, wire them into CI, and record exceptions with an owner and an expiry |

Each skill loads from `.agents/skills/<name>/SKILL.md`. Read `PERMISSIONS.md` beside it before use.
