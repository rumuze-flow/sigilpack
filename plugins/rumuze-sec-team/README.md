# rumuze-sec-team

A security team as skills. Twelve specialisations, each a short procedure with a proof for every step, a failure path, and the framework version it works to.

This is the first plugin for `sigilpack`. The core owns the source format; this pack owns the security content. `plugin.json` carries the manifest, the permission ceiling, the check and the basis; each `skills/<name>/` is the same shape as a core skill.

## Run it

```
python3 -m sigilpack validate --plugin rumuze-sec-team
python3 -m sigilpack test
python3 plugins/rumuze-sec-team/check_pack.py
python3 -m sigilpack emit
```

`sigilpack validate` covers the format, the permission ceiling and every emitted artefact. `check_pack.py` covers what the format cannot see: the pack's own tighter ceilings, the five required sections in every body, and a URL and a read date for every source.

## The team

| Skill | What it decides |
| --- | --- |
| `threat-model` | What can go wrong at each trust boundary, before code exists |
| `secure-code-review` | What in this diff gets exploited, named in CWE and OWASP vocabulary |
| `appsec-verify` | Where the application stands against ASVS 5.0.0, requirement by requirement |
| `web-pentest` | What to test on a running web app, and under which written scope |
| `api-security` | Whether object-level authorization holds, and the rest of the API Top 10 |
| `supply-chain` | Which components enter the build and what the build can prove |
| `cloud-iac` | What the declared infrastructure and container images expose |
| `detection-logging` | Which questions the logs can answer, and which events would go unseen |
| `incident-response` | What is true, what is preserved, what is contained, who is told |
| `vuln-triage` | What gets fixed first, by whom, by when |
| `ai-agent-security` | Whether an LLM or agent system can be steered, over-permissioned or drained |
| `secure-sdlc` | Which pipeline gates block a change, and how each one is proven to fail |

`secure-sdlc` is the one entry carried over from the first draft of this pack; the other eleven come from the pack as written. Where two frameworks cover the same work, the skill cites both and does the work once.

## What it costs, measured

`check_pack.py` recomputes this block from the files on every check and fails when it drifts, so no number here is typed by hand. Regenerate it with `python3 check_pack.py --print-cost`.

<!-- cost:start -->
12 skills. Descriptions run 179 to 291 characters; bodies run 39 to 45 lines. A body costs 945 to 1087 tokens at 4 characters per token, and its description adds at most 73 more: that is what a host holds once the entry activates.

| Skill | Description | Body | Tokens (/4) | Reference |
| --- | --- | --- | --- | --- |
| `ai-agent-security` | 217 chars | 42 lines | 1087 | yes, 39 lines |
| `api-security` | 191 chars | 40 lines | 989 | none |
| `appsec-verify` | 206 chars | 39 lines | 945 | yes, 51 lines |
| `cloud-iac` | 210 chars | 40 lines | 1080 | none |
| `detection-logging` | 179 chars | 39 lines | 968 | none |
| `incident-response` | 183 chars | 44 lines | 1022 | yes, 44 lines |
| `secure-code-review` | 181 chars | 39 lines | 1084 | yes, 54 lines |
| `secure-sdlc` | 291 chars | 41 lines | 953 | yes, 31 lines |
| `supply-chain` | 204 chars | 45 lines | 1085 | yes, 31 lines |
| `threat-model` | 200 chars | 41 lines | 1005 | yes, 49 lines |
| `vuln-triage` | 196 chars | 43 lines | 1024 | none |
| `web-pentest` | 185 chars | 42 lines | 1017 | yes, 50 lines |

8 of the 12 carry a reference: 31 to 54 lines, 556 to 969 tokens more if a reader opens it. No host opens one at load, so that cost is paid by choice.
<!-- cost:end -->

The whole team's name-and-description catalog, which a host lists before anything activates, is printed per target by `sigilpack measure`, with the cut each host applies. Nothing loads the team, and no skill loads another skill's depth.

We do not claim this is cheaper than a shorter pack. A December 2026 market study measured skills shortened by up to 54 percent and found cost per task at or above the original, so the claim here is about surviving the catalog cut and about round-trips, not about size. No entry in this pack has a with/without measurement yet, and every one says `unmeasured` in its contract until it does.

## Format decisions

The pack was written with provisional field names and asked the core to rename them rather than teach a second vocabulary. The core won:

- `plugin:` is gone from the skill. Membership is the directory, and the emitter writes `sigilpack.plugin` into the metadata of every artefact.
- `runtime:` and `permissions:` kept their names and took the core shape: `interpreter`, `packages`, `system`, `network`, `notes`, and `filesystem`, `network`, `exec`, `credentials`, `justification`.
- `budget:` is gone from the source. Those numbers were derived from the file itself, so storing them invited drift; `check_pack.py` and `sigilpack validate --budget` measure them on every run instead.
- `measurement:` is new, and it is the one block that holds a claim a file cannot measure: the with and without comparison. Absent a run, it says `unmeasured`.

One disagreement worth recording: the pack reported bodies of 52 to 59 lines. That counted the whole `SKILL.md` including frontmatter. Body-only lines are 39 to 45. Both are inside the pack's 90 line ceiling, so the claim was imprecise, not wrong; the table above is body-only.

## What this plugin is not

It does not scan, exploit, patch, image a disk or query a SIEM. It reads what it is given and produces a document a person can act on. Two skills make read-only lookups at named hosts; two act only on a target inside a scope the user wrote; the rest declare no network. The validator fails the build if a skill asks for more than the plugin grants.

`NOTES.md` records what was left out and why. `SOURCES.md` is the version table for every source, read on 2026-12-09.
