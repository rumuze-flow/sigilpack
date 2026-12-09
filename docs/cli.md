# CLI reference

Every command, every flag, and the exit codes. The same text is in `sigilpack <command> --help`; this page adds what the help cannot say, and `sigilpack validate` fails when a command is missing here.

```
sigilpack <command> [flags]
python3 -m sigilpack <command> [flags]      # from a checkout, no install needed
```

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | the command did its work |
| 1 | the command ran and found a problem: a failed check, an entry that cannot run, a stale page |
| 2 | the caller is wrong: an unknown target, a directory this tool did not create, a command that needs a checkout, a missing input file |
| 77 | a declared package is not installed here, so the command cannot run on this machine |

A 1 is a result. A 2 is a correction the caller has to make. A 77 means the host is missing something, and the message names the `pip install` line.

## Commands

### `sigilpack version`

Prints `sigilpack <version>`. No flags.

### `sigilpack list [--json]`

Lists the core entries and each pack with its skills. `--json` prints the same as objects: name, description, version, status, targets, permissions, runtime and check for every entry.

### `sigilpack show <name>`

Prints one entry's contract as JSON, or one pack's manifest plus its skills. Exit 2 when the name is unknown.

### `sigilpack install`

Writes the entries into the directory a host loads skills from.

| Flag | What it does |
| --- | --- |
| `--target <host>` | `claude-code`, `codex`, `gemini-cli`, `antigravity` or `agents`. Detected from the directory when omitted |
| `--scope project\|user` | the working directory (default) or the home directory |
| `--dir <path>` | an exact destination instead of the host's documented path |
| `--entry <name>` | install only this entry; repeatable |
| `--all` | install entries whose declared runtime is not met here |
| `--force` | overwrite an entry directory this tool did not create |
| `--dry-run` | print every file and path it would write, write nothing |

Detection looks for `CLAUDE.md` and `.claude/` (claude-code), `AGENTS.md` and `.agents/` (codex, agents), `.gemini/` and `GEMINI.md` (gemini-cli), `.antigravity/` (antigravity). More than one match, or none, is a usage error that names the choices rather than a guess.

An entry whose declared `runtime.packages` or `runtime.system` is not present here is skipped, and the reason is printed with the `pip install` line. Only a required dependency skips anything; see the optional rule below. `--all` installs it anyway. If every selected entry is skipped, nothing is written and the command exits 1, naming what each one is missing.

A dependency the entry declares under `runtime.optional` never skips anything. The entry is installed and one `note` line names what is missing and what still works, so an entry that can do most of its job without an extra stays available instead of disappearing.

The manifest `.sigilpack-install.json` at the install root records the tool version, the target, the scope, the time, and every file written per entry. `uninstall` reads it.

`antigravity` has no documented user-scope path, because its load path is a plugin's `skills/` directory inside a workspace. Asking for `--scope user` there is a usage error that says so.

### `sigilpack uninstall`

Removes exactly the files the manifest names, prunes the directories that become empty, and leaves everything else alone.

| Flag | What it does |
| --- | --- |
| `--target`, `--scope`, `--dir` | the same destination rules as install |
| `--entry <name>` | remove only this entry; repeatable |
| `--dry-run` | print what it would remove, remove nothing |

With no manifest at the destination it exits 2 and says the tool did not install anything there.

### `sigilpack doctor [--target <host>]`

Reports what this machine has and what it is missing, before a user finds out the hard way.

What it checks, line by line:

1. The Python version and the interpreter path running it.
2. The sigilpack version and the tree it resolved: a checkout, `SIGILPACK_ROOT`, or the copy inside the installed package.
3. The host it detected from the working directory, and the install path for the project scope and the user scope.
4. For every entry, the declared `runtime.packages` (imported by name) and `runtime.system` (looked up on `PATH`), and therefore whether it can run here, with the missing list and the `pip install` line. A missing `runtime.optional` dependency does not change the answer: the entry stays a yes, and the note says which reduced form it runs in.
5. For the detected host, whether anything is installed, whether every installed entry still runs, and which installed entries are running reduced because an optional dependency is absent.
6. What the tool will touch, and what it will not: host settings, `AGENTS.md`, `CLAUDE.md`, plugin manifests, anything else.

Exit 0 when every entry can run here, 1 when one cannot, 2 on a usage error.

### `sigilpack validate`

Checks the source tree, the plugin layer and every emitted artefact for every target.

| Flag | What it does |
| --- | --- |
| `--target <t>` | check one target instead of all five |
| `--plugin <name>` | check one pack |
| `--strict` | fail a `status: draft` entry |
| `--budget` | print the catalog budget against each host's cut |
| `--json` | print the report as JSON |

Exit 1 when any check fails. Warnings do not fail the build.

### `sigilpack emit`

Writes the five target trees.

| Flag | What it does |
| --- | --- |
| `--target <t>` | one target, or `all` (default) |
| `--out <dir>` | write somewhere other than `dist/` |
| `--check` | compare instead of write; exit 1 when dist is stale |
| `--quiet` | no per-target line |

### `sigilpack measure [--check] [--json]`

Computes the cost of every entry and every target from the files, writes `measurements/cost.json` and `docs/measurements.md`, and prints the table. `--check` compares instead of writing and exits 1 when the page is stale.

### `sigilpack bench plan|run|record`

The pass-rate harness.

| Command | What it does |
| --- | --- |
| `bench plan` | validate the task set: one task per entry, supported check types, no orphan tasks |
| `bench run` | one turn per task, with and without the entry, scored by deterministic checks. `--provider`, `--model`, `--mode both\|with\|without`, `--limit`, `--dry-run`, `--out`. Without `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` it exits 77 and names the variable |
| `bench record` | write a scored result into the entry's `measurement` block. `--results <file>`. Refuses a dry-run file |

The harness does not execute tools. Its pass rate is text level, and every result file says so.

### `sigilpack test [--json]`

Runs every skill's and pack's own `check`, plus the repository tests, and reports pass, skip (exit 77) or fail. Exit 1 when any check fails.

### `sigilpack check [paths...]`

Checks study records under `runs/` for completeness: the header fields, the ten sections the protocol names, and exactly one decision.

### `sigilpack rename`

The project name lives in `project.json`. This lists and moves the copies.

| Flag | What it does |
| --- | --- |
| `--check` | list every file that still mentions the name |
| `--to <name>` | rewrite the files the tool owns |
| `--slug`, `--package`, `--script` | override one field of the new name |
| `--dry-run` | print the plan, write nothing |

## Commands that need a checkout

`emit`, `validate`, `measure`, `rename`, `bench` and `check` read or write generated trees (`dist/`, `measurements/`, the entry contracts). From an installed package they exit 2 with a one-line message naming the two ways to give them a tree: clone the repository, or set `SIGILPACK_ROOT` to a checkout.

`install`, `uninstall`, `doctor`, `list`, `show` and `version` work from an installed package with no checkout, because the package ships the entries.
