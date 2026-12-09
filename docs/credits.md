# Credit discipline

Rules, each with the evidence behind it. Two of them are about getting found, two are about round-trips, and one is about not lying.

## What we do not claim

We do not claim that a small library costs fewer credits. A December 2026 market study measured skills shortened by up to 54 percent and found cost per task at or above the original, with one benchmark reporting token overhead up to 451 percent higher and no change in pass rate. Shorter is not cheaper. Any claim in this repo that a saving exists comes from a with/without measurement on this library, and today none of the entries has one.

We also do not claim to be the strongest library by catalog size or the best emitter. Both are occupied by other projects, and neither is something a reader can check from here.

## What survives, and why

**R1. The description is the only part that must survive truncation.** Before a skill triggers, the host holds a catalog of names and descriptions, and hosts cut that catalog: Codex cuts at 2 percent of the context window, or 8,000 characters when the window is unknown; Antigravity counts every description against a 20,000 token budget it shares with every other skill and MCP tool. A description that is cut, or evicted, is a skill that never loads. Write the trigger words first, keep the whole description under 400 characters, and put the "when not to use" at the end where losing it hurts least.

**R2. 400 characters, not 1,024.** The standard ceiling is 1,024. Claude Code truncates description plus `when_to_use` at 1,536 in the listing. At 400 characters a skill stays whole in a crowded list, which is the only property we can defend.

**R3. The body must survive the preload cut.** Antigravity truncates a preloaded body at 24,000 bytes from the bottom and keeps the top. A 33,000 byte body loses its last third there, silently, which is how a skill appears to work and quietly skips its own final steps. Under 500 lines and under 24,000 bytes, with the exit condition never last.

**R4. Fewer round-trips is the lever that actually shows up.** A procedure that names the command, the file and the exit condition takes fewer turns than one that describes an approach. Every entry here states its steps in order, gives the script to run where one exists, and ends with a condition the model can check. The measurement to run on any entry is tool calls per task with it and without it.

**R5. Deterministic work goes to a script.** A 40 line code block in the body is read every time the skill loads. The same 40 lines in `scripts/` run when called, and only their output enters context. This is not a token saving on its own; it is what keeps the procedure short enough to finish in fewer turns.

**R6. Detail goes to references, linked by path.** A reference is read when the model decides it needs it. One file per job, named for the job, linked from the body so the link is checkable.

**R7. The library has a budget too.** Codex gives the whole skill list 2 percent of the context window, 8,000 characters when the window is unknown. The validator fails the build when the emitted listing passes 8,000 characters or about 8,000 tokens, and warns at 6,400 characters.

**R8. Every entry carries a with/without measurement, or says unmeasured.** The cost side is computed: `python3 -m sigilpack measure` writes `docs/measurements.md` from the files, and `--check` fails the build when the page and the tree disagree. The pass-rate side is run: `python3 -m sigilpack bench run` needs a model API key, and without one it exits 77 and names the variable rather than producing a number. `bench record` writes the result into the entry, so a pass rate is never typed by hand. The contract has a `measurement` block: `status`, `method`, `with`, `without`, `date`. An entry with `status: unmeasured` prints the word in `PERMISSIONS.md` and in the metadata of every emitted artefact, so no reader is left to infer a benefit. A `measured` entry needs both figures and the date of the run. `python3 -m sigilpack measure` prints the per-entry numbers and writes the page; `python3 -m sigilpack validate` fails the build if the block is missing.

## The measurement we run

Take five tasks that the entry claims to cover. Run each twice, once with the entry available and once without, same model, same starting state. Record: tool calls, wall time, and whether the output was usable without correction. `with` and `without` hold those numbers in one line each; `method` says which tasks and what was held constant.

## The first three runs to do

1. `pdf-documents`: five PDF tasks, comparing tool calls and corrections.
2. `vuln-triage`: one findings file, comparing the queue the model produces with and without the entry.
3. `incident-response`: one log export, comparing the timeline and the review draft.

Until those exist, every entry in this library is `unmeasured`, and this page says so.
