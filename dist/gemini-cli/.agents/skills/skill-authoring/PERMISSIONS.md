# Permissions: skill-authoring

| What | Value |
| --- | --- |
| filesystem | read |
| network | false |
| exec | `python3 tools/validate.py` |
| credentials | none |

## Runtime

- interpreter: python3
- packages: none
- system: none
- network: no
- notes: none: the check runs the repo validator, which uses the Python standard library only

## Justification

nothing beyond read access is requested

## Measurement

Unmeasured. This entry claims no saving until a with and without run exists.

- planned method: run the same authoring request with and without the skill and compare the number of tool calls and the reviewer's corrections
