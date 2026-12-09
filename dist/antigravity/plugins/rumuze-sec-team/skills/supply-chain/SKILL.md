---
name: "supply-chain"
description: "Check dependencies, build and release integrity against OWASP A03:2025, the NIST SSDF and SLSA v1.2. Use before a release, after a dependency change, or when someone asks whether the build can be trusted."
license: "Apache-2.0"
compatibility: "any model, no code shipped with the entry; no third-party packages; network: yes"
metadata:
  sigilpack.version: "0.1.0"
  sigilpack.owner: "rumuze-flow"
  sigilpack.status: "draft"
  sigilpack.runtime: "any model, no code shipped with the entry + 0 packages"
  sigilpack.permissions: "filesystem=read-write network=true exec=1 credentials=0"
  sigilpack.source: "sigilpack/plugins/rumuze-sec-team/skills/supply-chain"
  sigilpack.measurement: "unmeasured, no benefit claimed"
  sigilpack.target: "antigravity"
---

# Supply chain review

A03:2025 is new as a category, and it is the one where a small team has the least visibility and the most exposure: you inherit every decision your dependencies, your CI and your registry made.

## Inputs
- Lockfiles and manifests for every ecosystem in the repo, including the ones nobody looks at (CI actions, Dockerfiles, dev tooling).
- CI configuration: workflow files, runner type, secrets available to the job, permissions granted to the token.
- Release artefacts, or the registry entry for the published package.
- The SBOM if one exists; if it does not, that is finding number one.

## Procedure
1. **Inventory what you actually ship**, direct and transitive, including build-time dependencies. Generate an SBOM if none exists. *Proof: the SBOM, with a count of direct and transitive components.*
2. **Check pinning and integrity**: exact versions or a lockfile with hashes; no floating tags; container base images by digest, not tag. *Proof: the lockfile hash line for one dependency, and the list of anything unpinned.*
3. **Check for known exploitation, not just known vulnerabilities**: anything in CISA KEV is being exploited now; EPSS gives the 30-day probability for the rest. *Proof: the KEV hits, and the EPSS scores for the top few by exposure.*
4. **Verify the build**: what produces the artefact, on what runner, with which credentials, and whether provenance is attested. State the SLSA level you can evidence, not the one you want. *Proof: the provenance attestation, or the statement that none exists.*
5. **Verify the release**: artefact signing, verification in the consuming pipeline, and whether a compromise of the maintainer account would let someone publish as you. *Proof: the signature, and the verification step that consumes it.*
6. **Check the CI's own permissions**: workflow token scope, secrets exposed to pull requests from forks, third-party actions pinned by commit, and whether a workflow can be edited by someone who cannot merge. *Proof: the permissions block and the action pins.*
7. **Check dependency confusion and typosquatting**: internal package names that also exist publicly, packages with no repository, recently transferred maintainers, install scripts. *Proof: the check you ran per namespace.*
8. **Write it up with the SSDF practice each check satisfies** (`references/ssdf-checks.md`), the gaps, and the one change with the best risk reduction. *Proof: every row maps to a practice or is marked "no control".*

## Tools

- `scripts/sbom_diff.py`: checks the shape of the output and reports gaps. Run `python3 scripts/sbom_diff.py --selftest` to prove it works, then point it at your file.

## Done when
- Every dependency has an origin, a pinned version and an integrity hash, or is listed as unpinned.
- The build and release claims are either evidenced (provenance, signature, verification) or recorded as absent.
- CI permissions are stated, and the riskiest one has a named fix.

## When it fails
- **No lockfile.** That is a finding, not a blocker: report the unpinned set and the exposure it creates, then continue with what is pinned.
- **No registry or network access.** Do the repository-side checks (pinning, CI permissions, install scripts, image digests) and mark the advisory lookups unverified. Never guess a CVE's status.
- **A build you cannot reproduce.** Say so plainly. "We cannot rebuild this artefact from this repository" is a serious finding and belongs at the top of the report.
- **A dependency is abandoned but critical.** Record the fork-or-replace decision with an owner and a date; do not silently keep it and call the review clean.
- **The user asks you to publish or sign something.** That is a release action, not a review. Stop and hand it back.

## Sources

*All sources read on 2026-12-09; versions are in `SOURCES.md` at the pack root.*

- OWASP Top 10 2025, A03 Software Supply Chain Failures (S1) — https://owasp.org/projects/top-ten — read 2026-12-09
- NIST SP 800-218 SSDF 1.1, PS.1–PS.3 and PW.4 (S17) — https://csrc.nist.gov/pubs/sp/800/218/final — published 2022-02
- SLSA specification v1.2, approved (S21) — https://slsa.dev/spec/ — read 2026-12-09
- CISA Known Exploited Vulnerabilities catalog (S24) — https://www.cisa.gov/known-exploited-vulnerabilities-catalog
- FIRST EPSS (S23) — https://www.first.org/epss/
