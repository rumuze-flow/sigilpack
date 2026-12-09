# SSDF practices to checks

Read this at step 8. The SSDF is a set of outcomes, not a checklist, so each row below names the outcome and the artefact that shows it.

| SSDF practice | Outcome | Artefact that proves it |
|---|---|---|
| PO.1, define security requirements | Requirements exist and are traced | The requirement list, and where each is tested |
| PO.3, implement supporting toolchains | The build is automated and repeatable | CI config, pinned toolchain versions, reproducible build output |
| PS.1, protect all forms of code | Only authorized changes reach the release | Branch protection or equivalent, signed commits (optional), review record |
| PS.2, provide a mechanism to verify release integrity | A consumer can check what they got | Signature and the verification step that runs on install |
| PS.3, archive and protect each release | Releases are retained with provenance | Provenance attestation, archived artefact, retention policy |
| PW.4, reuse well-secured software | Components are current and vetted | SBOM, pinning, KEV/EPSS triage, licence check |
| PW.7, review and test code | Security review is part of change | Review record, tests that cover the security-relevant paths |
| RV.1, identify and confirm vulnerabilities | You learn about new flaws in what you ship | Advisory feed or scanner, and the triage decision it produces |

## SLSA, stated honestly

SLSA v1.2 has a Build track and a Source track. Build levels run 1 to 3, Source levels 1 to 4, and each level is a claim about evidence, not a badge:

- Build L1: the build is scripted and provenance exists.
- Build L2: the build runs on a hosted platform with signed provenance.
- Build L3: the platform is hardened so provenance cannot be forged by the build itself.

Write the level you can evidence, and name what is missing to reach the next one. A repo claiming L3 with no attestation is worse than a repo claiming nothing, because the claim will be trusted.

## The four questions worth asking about any CI

1. Can a pull request from a fork reach a secret? Look at the trigger and the secret exposure, not the docs.
2. Can a workflow be changed by someone who cannot merge to the protected branch?
3. Are third-party actions pinned to a commit, or to a tag that can be moved?
4. Does the release job hold a token that can publish more than the release itself?
