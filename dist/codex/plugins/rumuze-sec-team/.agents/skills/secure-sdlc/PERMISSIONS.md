# Permissions: secure-sdlc

Part of the `rumuze-sec-team` plugin. Its permissions are inside the plugin's ceiling.

| What | Value |
| --- | --- |
| filesystem | read-write |
| network | false |
| exec | none |
| credentials | none |

## Runtime

- interpreter: python3
- packages: none
- system: none
- network: no
- notes: pure reading and writing of configuration and policy; no packages, no network

## Justification

reads pipeline configuration and writes gate definitions and policy notes; does not change CI settings itself

## Measurement

Unmeasured. This entry claims no saving until a with and without run exists.

- planned method: run the same authoring request with and without the skill and compare the number of tool calls and the reviewer's corrections
