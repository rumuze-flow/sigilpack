# Permissions: secure-code-review

Part of the `rumuze-sec-team` plugin. Its permissions are inside the plugin's ceiling.

| What | Value |
| --- | --- |
| filesystem | read |
| network | false |
| exec | none |
| credentials | none |

## Runtime

- interpreter: any model, no code shipped with the entry
- packages: none
- system: none
- network: no
- notes: tools: read; approval: 

## Justification

reads the diff, the files it touches, config, test files; writes none unless the user asks for a report file

## Measurement

Unmeasured. This entry claims no saving until a with and without run exists.

- planned method: run the same review task twice, once with the skill available and once without, and compare tool calls and the reviewer's corrections
