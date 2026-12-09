# Gates worth having

Each gate lists what it inspects, when it fails, and the evidence it leaves. Map the ones you install to an SSDF practice group so a reader can see why they are there.

## Dependency policy

Inspects the lockfile and the resolved dependency tree. Fails on a component that violates the policy: a version with a known exploited vulnerability, an unmaintained package past the age limit, a package from a registry outside the allowlist, a licence outside the approved set. Evidence: the resolved tree and the diff against the last release. Practice group: protect the software.

## Secret scanning

Inspects every commit and the build log. Fails on a high-confidence credential pattern. Evidence: the commit, the rule that matched, and confirmation that the credential was rotated. A gate that only warns about secrets teaches people to ignore it.

## Static analysis on changed code

Inspects only the files the change touches, so it stays fast. Fails on a small set of high-signal rules agreed with the team. Evidence: rule, location, and the reviewer's decision. Practice group: produce well-secured software.

## Signed build artefacts

Inspects the artefact before release. Fails when the artefact is unsigned or its provenance does not match the source revision. Evidence: the signature, the source revision, the builder identity. Practice group: protect the software.

## Threat model present for design changes

Inspects the change for a design-level trigger: a new external interface, a new data store, a new trust relationship. Fails when the change matches a trigger and no current threat model is linked. Evidence: the linked model and its date. Practice group: prepare the organization.

## Vulnerability response clock

Not a pipeline gate but the gate that makes the rest honest: every finding from a release has an owner and a due date, and the release note says how many are open. Practice group: respond to vulnerabilities.

## Choosing the first five

Take dependency policy, secret scanning, static analysis on changed code, signed artefacts, and the vulnerability response clock. Add the threat model trigger when design changes are frequent. Leave the rest until those five are real.
