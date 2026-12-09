# The worksheet

Read this at step 3. The worksheet is the whole method: if it is right, the report writes itself.

## Columns

| Column | What goes in it |
|---|---|
| `id` | The requirement as published, written `v5.0.0-<id>` |
| `area` | The chapter or section name as published in 5.0.0, copied, not paraphrased |
| `level` | The lowest level the requirement belongs to (1, 2, 3) |
| `in_scope` | yes / no, with the reason for no |
| `status` | pass / fail / not-applicable / not-verified |
| `evidence` | A pointer: `path:line`, config excerpt, request+response, test id. Never a sentence like "looks fine" |
| `finding` | Empty on pass; on fail, the exploit path in one sentence |
| `owner` | Who fixes it, and by when |
| `recheck` | Date and result of the second look |

## The four statuses, and what each one requires

- **pass**: an artefact exists that a second person could open. If the evidence is a manual test, it names the request and the response.
- **fail**: the artefact shows the requirement is not met, or the code path clearly violates it.
- **not-applicable**: the feature does not exist in this application (no file upload, no OAuth). The reason is written; "we don't do that" is not a reason.
- **not-verified**: it may pass, but nothing you hold proves it. This is the honest status for everything you could not reach, and it must appear in the summary with what access would settle it.

## Areas, and which sibling skill does the deep work

Copy the exact chapter names from the 5.0.0 release; the list below is a routing aid in plain language, not the standard's wording.

| Area of the standard | Deep work belongs to |
|---|---|
| Architecture, threat modelling, secure design | `threat-model` |
| Authentication, sessions, credential storage | this skill, plus `secure-code-review` for the implementation |
| Access control, including object-level | `api-security` for endpoints, `secure-code-review` for the code |
| Validation, encoding, injection prevention | `secure-code-review` |
| Cryptography, secret management | `secure-code-review`, then this skill for key lifecycle |
| Error handling and logging | `secure-code-review` for the code, `detection-logging` for whether anyone would see it |
| Data protection, communications | this skill |
| Configuration, files and resources, APIs | `cloud-iac` for infrastructure, `api-security` for the API surface |
| Business logic and anti-automation | this skill, with the product owner present |
| Supply chain and dependencies | `supply-chain` |

## Evidence that counts, and evidence that does not

Counts: a file and line, a config value, a captured request and response, a test name and its result, a screenshot of a setting with the URL visible.

Does not count: a vendor's claim, a comment in the code, a previous report with no artefact, an answer in a meeting, "the framework handles it".

## The line that keeps the report honest

Put this at the top of every report: *This is a verification against ASVS 5.0.0 at level <L>, of <scope>, at revision <commit>, on <date>. Requirements marked not-verified were not tested.* Without it, a reader will treat the gaps as passes.
