# Permissions: incident-response

Part of the `rumuze-sec-team` plugin. Its permissions are inside the plugin's ceiling.

| What | Value |
| --- | --- |
| filesystem | read-write |
| network | true |
| exec | `scripts/timeline.py` |
| credentials | none |

## Runtime

- interpreter: any model, no code shipped with the entry
- packages: none
- system: none
- network: yes
- notes: tools: read, write, shell; network: only to the systems being contained, as authorized; approval: any containment action, any write, any outbound message

## Justification

reads logs, alerts, config, the affected systems as authorized; writes docs/security/incidents/<date>-<slug>.md; network only the systems being contained, as authorized

## Measurement

Unmeasured. This entry claims no saving until a with and without run exists.

- planned method: run the same review task twice, once with the skill available and once without, and compare tool calls and the reviewer's corrections
