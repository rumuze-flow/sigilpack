# What is in the pack, what is not, and why

Written 2026-12-09, for the first plugin. The honest version, because a pack that looks complete and cannot do half of it costs more than a small one that says so.

## The method

I took the specialisations from what the frameworks themselves organise work into, not from a list of job titles: OWASP's project families (Top 10, ASVS, WSTG, API Top 10, Cheat Sheets), NIST's SSDF and incident-response publications, MITRE's ATT&CK, CWE and ATLAS, CIS Controls, and FIRST's scoring and prediction systems. Where two frameworks cover the same work (a design review is SSDF PW.1 and an OWASP threat model), the skill cites both and does the work once.

Eleven skills came out of that. A twelfth was cut, not forgotten: see below.

## Left out on purpose

| Left out | Why |
|---|---|
| GRC and audit evidence (SOC 2, ISO 27001 readiness) | Produces paperwork, not a testable finding. Needs the organisation's control set, its auditor and its scope decisions, none of which a skill can see. Deferred until there is a real audit to prepare for. |
| Red team and exploit development | Needs a lab, an authorization, and a person accountable for what gets run. It is also the wrong default for an agent: the value is in review and verification, not in writing weaponised code. |
| Malware analysis and reverse engineering | Needs a sandbox and tooling we do not ship, and the output is not verifiable from a repository. |
| Network and infrastructure penetration testing | Scope, tooling and legal authority are all external. The web and API skills cover the part that a code-shaped agent can do honestly. |
| Cryptography design (protocol design, key ceremonies) | A design skill here would be advice without evidence. The review questions that do have evidence (algorithm choice, mode, key handling, randomness, secret storage) live in `secure-code-review` and `appsec-verify`. |
| Privacy and data-protection law | Legal domain. A skill would produce confident, unauditable claims about jurisdictions. `threat-model` asks the data-class question; the legal answer belongs to a lawyer. |
| Mobile app testing (MASTG) | Needs a device or emulator and an app binary. It is the strongest candidate for the next plugin, and it is not in this one. |
| Cloud provider API checks (live posture scanning) | The plugin declares `network: none` except two read-only lookups. `cloud-iac` reviews declared state (IaC) and says plainly when it is not looking at deployed state. |
| Digital forensics as its own skill | Folded into `incident-response` as evidence preservation (order of volatility, hashing, chain of custody, SP 800-86). A separate skill would promise imaging and memory capture we cannot run. |

## What each skill cannot do (said in the skill, repeated here)

- No scanner integration. `secure-code-review` reads code; it does not run Semgrep, and it does not pretend a linter ran.
- No SIEM. `detection-logging` writes the requirement and, where useful, a Sigma rule; it cannot query your SIEM or prove a rule fires in it.
- No cloud credentials. `cloud-iac` reviews what is in the repository and labels it as declared, not deployed.
- No live target. `web-pentest` and `api-security` produce the plan, the test cases and the evidence standard; running them needs a target and an authorization that the user supplies.
- No CVE database of its own. `vuln-triage` reads KEV, EPSS and NVD over the network, and marks a CVE unverified when the lookup fails rather than guessing.

## Format reconciliation

Resolved when the pack was folded into the core, 2026-12-09. The core owns the fields; the pack was adjusted, not the core.

- `name`, `description`, `license` stayed as written.
- `plugin:` was dropped from each skill. Membership is the directory, and the emitter writes `sigilpack.plugin` into the metadata of every emitted artefact.
- `runtime:` kept its name and took the core shape: `interpreter`, `packages`, `system`, `network` as a boolean, `notes` carrying the tools and approval lines.
- `permissions:` kept its name and took the core shape: `filesystem`, `network`, `exec`, `credentials`, `justification`. The `reads` and `writes` lists became the justification text; `network_exceptions` became `network: true` with the hosts named in the justification, so the ceiling check in the validator can read them.
- `budget:` was removed. The numbers it held were derived from the file itself, which is exactly what a stored number cannot be trusted to stay equal to. `check_pack.py` and `sigilpack validate --budget` measure them on every run.
- `measurement:` was added as a core field: status, method, with, without, date. Every entry in this pack is `unmeasured` until a run exists, and says so in its own contract and in every emitted artefact.
- `check:` in the manifest is `python3 check_pack.py`; each skill checks itself through the same script with `--skill <name>`.
- One measurement disagreement is recorded in `README.md`: the 52 to 59 line bodies counted frontmatter. Body-only is 39 to 45 lines.

## Unverified, and marked as such

- **CIS Controls version.** v8.1 (June 2024) is what the CIS site and its press release show as current; I found no v9 release. If v9 exists, `cloud-iac` should be re-pointed at it.
- **OWASP WSTG version.** v4.2 is the current stable release and v5.0 is in development, per the project page. The skill cites v4.2 and says the numbering may shift in v5.0.
- **CIS Benchmarks.** Cited as a family of baselines, without a version, because the benchmark for a given platform is versioned separately and I did not verify a specific one.
- **SANS material.** The SANS incident-handler framing (preparation, identification, containment, eradication, recovery, lessons learned) is widely used and close to NIST's, but I did not verify a citable SANS URL, so `incident-response` cites NIST SP 800-61r3 only.
- **The Agentic Top 10 entries.** Taken from the OWASP GenAI announcement post of 2025-12-09, which names all ten with their ASI ids. The full PDF was not read; the mitigations per entry in `ai-agent-security` are the skill's own tests, not OWASP's wording.

## Correction from the market study, 9 Dec 2026

The study landed after this pack was drafted, and it changed the claim, not the content. Count is not winnable: a published plugin already ships 194 security-testing skills. The gap is trust at install, so the pack's claim is not "eleven is small", it is:

- every skill declares exactly what it reads, writes, reaches and executes, and nine of eleven declare `network: none`;
- the two that do reach the network name their hosts and the reason;
- the cost is measured by `check_pack.py` on every run and written back into each skill's `budget:` block, so no skill can claim a cost it does not pay;
- every procedure carries the framework version and the artefact that proves it is done.

If the study's scanned-skill flaws (36.8 percent with at least one, 13.4 percent critical; 38.8 percent containing shell commands against 4.0 percent declaring Bash) are the thing buyers now check, then a reviewer should be able to verify this pack the same way: read eleven short files, see what each one touches, run one script. That is the standard this pack is built to, and it is the one thing a 194-skill pack cannot do quickly.
