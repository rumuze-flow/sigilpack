---
name: "secure-sdlc"
description: "Put security gates into a delivery pipeline and prove each one can fail: pick the few that pay, define the evidence each produces, wire them into CI, and record exceptions with an owner and an expiry. Use when a team ships regularly and wants checks that block rather than a policy document."
license: "Apache-2.0"
compatibility: "python3; no third-party packages; network: no"
metadata:
  sigilpack.version: "0.1.0"
  sigilpack.owner: "rumuze-flow"
  sigilpack.status: "draft"
  sigilpack.runtime: "python3 + 0 packages"
  sigilpack.permissions: "filesystem=read-write network=false exec=0 credentials=0"
  sigilpack.source: "sigilpack/plugins/rumuze-sec-team/skills/secure-sdlc"
  sigilpack.measurement: "unmeasured, no benefit claimed"
  sigilpack.target: "claude-code"
---

# Secure SDLC gates

A gate is a check in the pipeline that can fail a change and that somebody has agreed to honour. Everything else is a policy document. This skill installs the few gates that pay and proves each one can fail.

## Inputs
- The pipeline configuration, and the last ten runs of it.
- The languages, package managers and artefact types in production.
- Who can approve an exception, and the branch and release process.
- The findings from the last two releases, if any exist.

## Procedure
1. **Inventory what already runs.** Every check, whether it blocks, who reads the result. Most teams find three checks nobody looks at. *Proof: a table of check, blocking yes/no, reader.*
2. **Pick five gates that match the risk**, from the list below and the fuller checklist in `references/gates.md`, which names the SSDF practice group behind each. Twenty gates get bypassed on a Friday. *Proof: the five, each with a reason tied to a real failure or a real finding.*
3. **Define each gate as four things:** what it inspects, the condition that fails, the evidence it produces, the person who owns the exception. *Proof: four lines per gate, no gate missing one.*
4. **Prove each gate can fail.** Run it once against a deliberately bad change and record the failing run. A gate that has never failed is untested. *Proof: a link or a log line for each failing run.*
5. **Wire it in where the work is.** Fast gates on pull request, slow ones on release, results in the place the developer already looks. *Proof: a change that was blocked, visible to the team.*
6. **Write the exception process:** who may waive, for how long, with what compensating control. Expiry is mandatory. *Proof: an expired exception that failed the build.*
7. **Measure two numbers monthly:** how often gates failed, and how long a failing gate stayed red. *Proof: the two numbers for the last month, written down.*

## The five gates worth having
- **Dependency policy:** fails on a known exploited version, an unmaintained package, a registry outside the allowlist, a licence outside the approved set.
- **Secret scanning:** fails on a high-confidence credential pattern, and the credential is rotated before the gate is cleared.
- **Static analysis on changed files only:** a small high-signal rule set agreed with the team, so it stays fast enough to keep.
- **Signed artefacts with provenance:** fails when the artefact is unsigned or its provenance does not match the source revision.
- **Vulnerability response clock:** every finding from a release has an owner and a due date, and the release note says how many are open.

## Done when
- Five gates block changes, each with a recorded failing run, an owner and a written exception path.
- The two monthly numbers exist, and somebody reads them.

## When it fails
- **The pipeline cannot be read.** Ask for the configuration and the last ten runs; do not design gates for a pipeline you have not seen.
- **A gate cannot be made to fail in a test.** It is not a gate yet. Leave it out rather than shipping decoration.
- **The team cannot fix a failure in a day.** The gate is too strict for this team today. Narrow it and say what it no longer covers.
- **Security is being asked to own the gates.** Gates belong to the team that ships; security owns the rule set and the exception review.

## Sources
- NIST SP 800-218 SSDF 1.1, practice groups PO, PS, PW and RV — https://csrc.nist.gov/pubs/sp/800/218/final — published 2022-02
- SLSA v1.2, build levels and provenance — https://slsa.dev/spec/
- OWASP SAMM, the maturity model these gates are placed against — https://owasp.org/www-project-samm/
- NIST Cybersecurity Framework 2.0, the Identify and Protect functions — https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final — published 2024-02-26
