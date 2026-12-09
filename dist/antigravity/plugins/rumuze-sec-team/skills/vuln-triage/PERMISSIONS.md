# Permissions: vuln-triage

Part of the `rumuze-sec-team` plugin. Its permissions are inside the plugin's ceiling.

| What | Value |
| --- | --- |
| filesystem | read-write |
| network | true |
| exec | `scripts/priority.py` |
| credentials | none |

## Runtime

- interpreter: any model, no code shipped with the entry
- packages: none
- system: none
- network: yes
- notes: tools: read, write; network: read-only lookups for a CVE id; approval: any network call, any write

## Justification

reads scanner output, asset inventory, exposure facts; writes docs/security/triage.md; network read-only lookups for a CVE id: api.first.org, www.cisa.gov, nvd.nist.gov

## Measurement

Unmeasured. This entry claims no saving until a with and without run exists.

- planned method: run the same review task twice, once with the skill available and once without, and compare tool calls and the reviewer's corrections
