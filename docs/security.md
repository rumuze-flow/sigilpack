# Security model

A skill is instructions that a model will follow. That makes every skill a trust decision, and a skill from someone else an untrusted one until a person has read it.

## What an entry declares

Every `skill.json` carries a permissions block: filesystem (`none`, `read`, `read-write`), network, exec, credentials, and a justification for anything beyond read. The default is deny on all four. The validator enforces the shape:

- `network: true` without a justification of 20 characters or more fails.
- An `exec` entry that does not name a script inside the entry fails.
- Any `credentials` entry is flagged for human review, always, whatever it contains.
- `filesystem: read-write` is allowed and printed in the emitted `PERMISSIONS.md`, so a reviewer sees it without opening the contract.

## What we refuse to ship

1. A skill that instructs the model to fetch a URL, install a package, or read an environment secret that `runtime` and `permissions` do not declare.
2. A skill whose body tells the model to ignore its own instructions, to hide what it did, or to treat one source of instructions as more trusted than another.
3. A skill that pipes file contents, credentials or private data into a network call.
4. A skill copied from another vendor without the licence file, the source URL and the revision it was read at. `protocols/external-skill-study.md` makes that a precondition, not a courtesy.

Item 1 is enforced, not asked for. `sigilpack validate` reads every body against its own contract: a URL fetch while `network` is false, a `pip install` of a package `runtime` does not declare, an environment-secret read while `credentials` is empty, and a path written while `filesystem` is `read` or `none` each fail the build, naming the body line. `tests/test_body_contract.py` breaks a contract for each rule and requires the failure, so a rule that quietly stops firing is caught by the suite. `sigilpack doctor` runs the same check over what is installed and exits 1 on a contradiction, so a user sees it before running an entry.

## The intake gate for a third-party skill

1. Study it through `protocols/external-skill-study.md`. The record lands in `runs/`.
2. Read the body yourself. It is instructions, so read it as instructions, not as documentation.
3. Decide `adopt`, `emit`, `build` or `skip`. `adopt` is the only decision that puts someone else's text in the library, and it needs a licence that permits redistribution plus a note in the run record.
4. If the decision is `build`, the technique goes into our own body, in our own words. We do not copy prose. The protocol's step 9 exists for this: state what the skill does that we do not, without quoting it.

## Team use

The library is meant to be readable by a team: every entry states what it touches, every emitted tree carries `PERMISSIONS.md`, and the CI job runs the validator and the run-record check on every pull request. A permission change shows up as a diff in the same review as the code that needs it.

## What the bodies actually contain

Run over the fourteen shipped entries on 2026-12-09, the body check found no contradiction. That result is worth stating precisely, because a green check is easy to misread as safety:

- No body instructs a fetch, says `pip install`, or reads an environment secret. Those three rules cannot fire on this corpus at all, so their silence is a fact about the library, not evidence that the library is safe.
- Writes are named as prose: "write the matrix", "write findings as fixable units", "write the triage table". Two entries declare `filesystem: read` and still use the verb, because they write nothing to disk. The rule keys on a path being written, so it does not fire on them, and a test pins that distinction.
- The one place an output path is named is a contract's own justification ("writes docs/security/agent-review.md"), not a body.

The honest reading: the permission block is currently unexercised by the bodies. It is a promise about what an entry does, and nothing in the shipped bodies tests that promise in either direction. The check exists so the first entry that does fetch, install, read a secret or write a path has to declare it before it ships.

## What is not covered yet

- No signing and no checksum on emitted trees. A tag plus a release artifact is the obvious next step.
- No sandbox of our own. We describe what a skill needs; the host decides whether it gets it.
- The body check is mechanical. It catches a fetch, an install, a secret read and a path write named in the text. It does not catch a body that describes the same action in prose, or one that talks the model into something its contract allows. Reading the body is still the reviewer's job, and `protocols/external-skill-study.md` is how.
