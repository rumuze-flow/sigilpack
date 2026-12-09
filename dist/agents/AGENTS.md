# sigilpack

Portable agent skills: one source, every host, checked before it ships.

| Skill | What it does | Needs |
| --- | --- | --- |
| `pdf-documents` | Read, extract, merge, split, rotate, fill or OCR PDF files | pypdf>=4.0, pdfplumber>=0.11, reportlab>=4.0 |
| `skill-authoring` | Write or revise an entry for this library: the description formula, the credit budgets, the permission block and the check | nothing |

## Plugin: rumuze-sec-team

A security team as skills: twelve specialisations, each a short procedure with a proof, a failure path and the framework version it works to. Built from what OWASP, NIST, MITRE, CIS and FIRST organise security work into.

| Skill | What it does | Needs |
| --- | --- | --- |
| `threat-model` | Turn a design into threats, decisions and testable controls before code exists | nothing |
| `secure-code-review` | Review a diff or module for the weaknesses that actually get exploited | nothing |
| `appsec-verify` | Verify an application against ASVS 5 | nothing |
| `web-pentest` | Plan and run manual web application tests from OWASP WSTG v4 | nothing |
| `api-security` | Test an API against the OWASP API Security Top 10 2023, object-level authorization first | nothing |
| `supply-chain` | Check dependencies, build and release integrity against OWASP A03:2025, the NIST SSDF and SLSA v1 | nothing |
| `cloud-iac` | Review infrastructure as code and container images for exposure, identity and baseline drift | nothing |
| `detection-logging` | Check whether an attack on this system would be logged, alerted and retained | nothing |
| `incident-response` | Triage, preserve evidence, contain and review a security incident on NIST SP 800-61r3 | nothing |
| `vuln-triage` | Decide what to fix first using CVSS v4 | nothing |
| `ai-agent-security` | Review an LLM or agent system for prompt injection, tool misuse, excessive agency and data leakage | nothing |
| `secure-sdlc` | Put security gates into a delivery pipeline and prove each one can fail: pick the few that pay, define the evidence each produces, wire them into CI, and record exceptions with an owner and an expiry | nothing |

Each skill loads from `.agents/skills/<name>/SKILL.md`. Read `PERMISSIONS.md` beside it before use.
