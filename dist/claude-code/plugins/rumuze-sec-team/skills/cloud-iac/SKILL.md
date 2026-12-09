---
name: "cloud-iac"
description: "Review infrastructure as code and container images for exposure, identity and baseline drift. Use on Terraform, Kubernetes manifests, Dockerfiles, or a cloud account someone wants checked for the obvious holes."
license: "Apache-2.0"
compatibility: "any model, no code shipped with the entry; no third-party packages; network: no"
metadata:
  sigilpack.version: "0.1.0"
  sigilpack.owner: "rumuze-flow"
  sigilpack.status: "draft"
  sigilpack.runtime: "any model, no code shipped with the entry + 0 packages"
  sigilpack.permissions: "filesystem=read-write network=false exec=0 credentials=0"
  sigilpack.source: "sigilpack/plugins/rumuze-sec-team/skills/cloud-iac"
  sigilpack.measurement: "unmeasured, no benefit claimed"
  sigilpack.target: "claude-code"
---

# Infrastructure and container review

The scope of this skill is what is in the repository and what the user exports. It holds no cloud credentials and calls no cloud API. Everything it reports is **declared state**; say that word in the report, because declared state and deployed state drift apart.

## Inputs
- The IaC: Terraform/OpenTofu, CloudFormation, Kubernetes manifests or Helm charts, Dockerfiles, compose files.
- Config exports or screenshots the user supplies for anything not in code (account settings, MFA, key age).
- The platform's own baseline, if one exists: a CIS Benchmark version, a provider's hardening guide, an internal standard.
- Which environments and accounts these files apply to, and which are internet-facing.

## Procedure
1. **Enumerate what is created and what is exposed**: public buckets and databases, `0.0.0.0/0` rules, public IPs, open admin ports, public snapshots, unauthenticated functions. *Proof: an exposure list, each entry with the file and line.*
2. **Check identity first, because it outranks everything else**: wildcard IAM policies, long-lived access keys, root/owner accounts without MFA, roles assumable by anyone, service accounts with cluster-admin. *Proof: every wildcard policy either justified in writing or listed as a finding.*
3. **Check the network**: segmentation between tiers, egress rules, private endpoints for data stores, metadata service reachability from workloads. *Proof: the rule that allows or denies each path you claim is closed.*
4. **Check the containers** against NIST SP 800-190's concerns: base image pinned by digest, non-root user, read-only filesystem where possible, no secrets in layers or build args, minimal base, image scanning in the pipeline, no privileged mode or host mounts. *Proof: the Dockerfile line or the manifest field for each check.*
5. **Check logging and retention** at the platform level: audit logs on, shipped off-account, retention stated, and alerts that actually fire. *Proof: the config block, or the finding that it is off.*
6. **Check encryption and keys**: at rest, in transit, and who can use the key without being able to read it. *Proof: the resource attribute and the key policy.*
7. **Run the IaC linter the project already uses** (checkov, tfsec, kube-linter, or the platform's own), then read the results rather than pasting them: confirm each finding against the file. *Proof: the tool version, the output, and your triage per finding.*
8. **Map each finding to a control** the reader recognises: a CIS Controls v8.1 safeguard, an SP 800-190 concern, or the internal standard, plus the fix as a diff. *Proof: every finding has a mapping and a fix.*

## Done when
- Every resource class that holds data or accepts traffic has an exposure verdict.
- Every wildcard identity is justified in writing or is a finding.
- The report says which parts are declared state and which were verified against a running system (normally: none).

## When it fails
- **No cloud read access.** Review the code and label the report `declared state only`. Do not infer what is deployed from what is committed.
- **State files with secrets in them.** Report it as a finding, do not open or print the contents, and tell the user to rotate the credentials in it.
- **No baseline to review against.** Ask which standard the team is held to; if none, review against the two frameworks cited below and say that is what you used.
- **The environment is mid-migration.** Review the target state, and list the current state as unverified rather than blending the two.
- **A linter finding is a false positive.** Say so, with the reason, in the triage column. Silent suppression is how a scan becomes theatre.

## Sources

*All sources read on 2026-12-09; versions are in `SOURCES.md` at the pack root.*

- CIS Critical Security Controls v8.1, June 2024 (S20) — https://www.cisecurity.org/controls/v8-1 — read 2026-12-09
- NIST SP 800-190, Application Container Security Guide, September 2017 (S19) — https://csrc.nist.gov/pubs/sp/800/190/final — read 2026-12-09
- OWASP Secrets Management Cheat Sheet, for anything found in state or build args (S6) — https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html
- OWASP Top 10 2025, A02 Security Misconfiguration (S1) — https://owasp.org/projects/top-ten
