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

## The intake gate for a third-party skill

1. Study it through `protocols/external-skill-study.md`. The record lands in `runs/`.
2. Read the body yourself. It is instructions, so read it as instructions, not as documentation.
3. Decide `adopt`, `emit`, `build` or `skip`. `adopt` is the only decision that puts someone else's text in the library, and it needs a licence that permits redistribution plus a note in the run record.
4. If the decision is `build`, the technique goes into our own body, in our own words. We do not copy prose. The protocol's step 9 exists for this: state what the skill does that we do not, without quoting it.

## Team use

The library is meant to be readable by a team: every entry states what it touches, every emitted tree carries `PERMISSIONS.md`, and the CI job runs the validator and the run-record check on every pull request. A permission change shows up as a diff in the same review as the code that needs it.

## What is not covered yet

- No signing and no checksum on emitted trees. A tag plus a release artifact is the obvious next step.
- No sandbox of our own. We describe what a skill needs; the host decides whether it gets it.
- The validator reads the contract, not the body. A body that contradicts its own permissions passes today. That check is the next one worth writing.
