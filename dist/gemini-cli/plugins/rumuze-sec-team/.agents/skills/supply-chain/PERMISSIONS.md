# Permissions: supply-chain

Part of the `rumuze-sec-team` plugin. Its permissions are inside the plugin's ceiling.

| What | Value |
| --- | --- |
| filesystem | read-write |
| network | true |
| exec | `scripts/sbom_diff.py` |
| credentials | none |

## Runtime

- interpreter: any model, no code shipped with the entry
- packages: none
- system: none
- network: yes
- notes: tools: read, shell; network: registries only, read-only; approval: any network call, any write

## Justification

reads lockfiles, manifests, CI config, build logs, SBOM, release artefacts; writes docs/security/supply-chain.md; network read-only registry lookups: registry.npmjs.org, pypi.org, proxy.golang.org

## Measurement

Unmeasured. This entry claims no saving until a with and without run exists.

- planned method: run the same review task twice, once with the skill available and once without, and compare tool calls and the reviewer's corrections
