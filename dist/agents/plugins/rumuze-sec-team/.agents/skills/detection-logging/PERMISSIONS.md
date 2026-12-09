# Permissions: detection-logging

Part of the `rumuze-sec-team` plugin. Its permissions are inside the plugin's ceiling.

| What | Value |
| --- | --- |
| filesystem | read-write |
| network | false |
| exec | none |
| credentials | none |

## Runtime

- interpreter: any model, no code shipped with the entry
- packages: none
- system: none
- network: no
- notes: tools: read, write; approval: any write

## Justification

reads logging config, log samples the user supplies, alert rules, the threat model; writes docs/security/detection-review.md, docs/security/rules/*.yml

## Measurement

Unmeasured. This entry claims no saving until a with and without run exists.

- planned method: run the same review task twice, once with the skill available and once without, and compare tool calls and the reviewer's corrections
