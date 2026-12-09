# Permissions: api-security

Part of the `rumuze-sec-team` plugin. Its permissions are inside the plugin's ceiling.

| What | Value |
| --- | --- |
| filesystem | read-write |
| network | true |
| exec | none |
| credentials | none |

## Runtime

- interpreter: any model, no code shipped with the entry
- packages: none
- system: none
- network: yes
- notes: tools: read, write, shell; network: target only, as scoped; approval: any request to the target, any write

## Justification

reads OpenAPI or schema, gateway config, the API as scoped; writes docs/security/api-review.md; network the target API only, inside the scope the user wrote

## Measurement

Unmeasured. This entry claims no saving until a with and without run exists.

- planned method: run the same review task twice, once with the skill available and once without, and compare tool calls and the reviewer's corrections
