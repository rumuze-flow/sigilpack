# Sources

Every source below was fetched and read on **2026-12-09**. The version column is what the source itself said that day. If a version has moved by the time you read this, the skill that cites it is out of date: re-read the source, do not trust this table.

| ID | Source | Version / status | Published | URL | Used by |
|---|---|---|---|---|---|
| S1 | OWASP Top 10 | 2025 edition, 8th installment, current release | 2025 | https://owasp.org/projects/top-ten | threat-model, secure-code-review, detection-logging, supply-chain |
| S2 | OWASP ASVS | 5.0.0, latest stable | 2025-05-30 | https://asvs.owasp.org/ | threat-model, secure-code-review, appsec-verify, api-security, web-pentest |
| S3 | OWASP API Security Top 10 | 2023 edition | 2023 | https://owasp.org/API-Security/editions/2023/en/0x11-t10/ | api-security, threat-model |
| S4 | OWASP WSTG | v4.2 stable, v5.0 in development | 2020 (v4.2) | https://owasp.org/projects/web-security-testing-guide | web-pentest |
| S5 | OWASP Threat Modeling Cheat Sheet | current page | n/a | https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html | threat-model |
| S6 | OWASP Secrets Management Cheat Sheet | current page | n/a | https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html | secure-code-review, cloud-iac |
| S7 | OWASP Code Review Guide | v2 (project page) | n/a | https://owasp.org/www-project-code-review-guide/ | secure-code-review |
| S8 | OWASP SAMM | current project | n/a | https://owasp.org/www-project-samm/ | appsec-verify (maturity placement only) |
| S9 | OWASP Top 10 for LLM Applications | 2025 list (LLM01–LLM10) | 2024-11 | https://genai.owasp.org/llm-top-10/ | ai-agent-security, threat-model |
| S10 | OWASP Top 10 for Agentic Applications | 2026 list (ASI01–ASI10) | 2025-12-09 | https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/ | ai-agent-security, threat-model |
| S11 | MITRE ATT&CK | v20.1, current since 2026-10-13 | rolling | https://attack.mitre.org/resources/versions/ | threat-model, detection-logging |
| S12 | MITRE ATLAS | 16 tactics, 235 techniques, 44 mitigations, 85 case studies | rolling | https://atlas.mitre.org/ | ai-agent-security |
| S13 | CWE Top 25 Most Dangerous Software Weaknesses | 2025 list | 2025-12 | https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25 | secure-code-review |
| S14 | NIST Cybersecurity Framework | CSF 2.0 (CSWP 29) | 2024-02-26 | https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final | incident-response, detection-logging |
| S15 | NIST SP 800-61r3 Incident Response Recommendations | Rev. 3, CSF 2.0 community profile | 2025-04-03 | https://csrc.nist.gov/pubs/sp/800/61/r3/final | incident-response |
| S16 | NIST SP 800-86 Guide to Integrating Forensic Techniques into Incident Response | final | 2006-08 | https://csrc.nist.gov/pubs/sp/800/86/final | incident-response |
| S17 | NIST SP 800-218 SSDF | 1.1 | 2022-02 | https://csrc.nist.gov/pubs/sp/800/218/final | threat-model, supply-chain |
| S18 | NIST SP 800-218A SSDF community profile for generative AI | final | 2024-07-26 | https://csrc.nist.gov/pubs/sp/800/218/a/final | ai-agent-security, supply-chain |
| S19 | NIST SP 800-190 Application Container Security Guide | final | 2017-09 | https://csrc.nist.gov/pubs/sp/800/190/final | cloud-iac |
| S20 | CIS Critical Security Controls | v8.1 | 2024-06 | https://www.cisecurity.org/controls/v8-1 | cloud-iac, detection-logging |
| S21 | SLSA specification | v1.2, approved | 2025 | https://slsa.dev/spec/ | supply-chain |
| S22 | FIRST CVSS | v4.0 | 2023-11 | https://www.first.org/cvss/v4-0/ | vuln-triage, web-pentest |
| S23 | FIRST EPSS | live model, daily scores | rolling | https://www.first.org/epss/ | vuln-triage |
| S24 | CISA Known Exploited Vulnerabilities catalog | live catalog | rolling | https://www.cisa.gov/known-exploited-vulnerabilities-catalog | vuln-triage, supply-chain |
| S25 | Agent Skills specification | current | 2026 | https://agentskills.io/specification | format and ceilings for every skill |
| S26 | MCP Security Best Practices | spec revision 2025-06-18 | 2025-06 | https://modelcontextprotocol.io/specification/2025-06-18/basic/security_best_practices | ai-agent-security |
| S27 | SigmaHQ rule repository | main branch | rolling | https://github.com/SigmaHQ/sigma | detection-logging |

## Not cited, and why

- **ISO/IEC 27001:2022** — real and relevant, but a control-catalogue mapping is an audit exercise, not a procedure, and I did not fetch the standard (it is paywalled). No skill claims it.
- **PCI DSS 4.0.1** — paywalled, and only applies to card data. Out of scope for a first pack.
- **SANS reading room** — the incident-handling vocabulary practitioners use is close enough to NIST's that citing NIST alone keeps the procedure checkable.
- **Vendor security guidance** (cloud provider hardening baselines) — every provider publishes its own; a skill that picks one ages badly. `cloud-iac` asks for the baseline the user's platform publishes and reviews against that.
