# sigilpack source format, v0.2

A skill is one directory, under `skills/` for the core or under `plugins/<pack>/skills/` for a pack. The source is ours. The emitted `SKILL.md` belongs to whichever host reads it.

```
skills/<name>/
  skill.json        the contract: identity, runtime, permissions, targets
  body.md           the instructions, exactly as the model reads them
  references/       detail read on demand, linked from the body
  scripts/          deterministic work the body calls instead of describing
```

## skill.json

Required keys, all of them:

| Key | Rule |
| --- | --- |
| `name` | kebab-case, 1 to 64 characters, matches the directory name |
| `description` | what it does, when to use it, when not to. 400 characters or fewer. Hard ceiling 1,024 |
| `version` | semver |
| `license` | SPDX identifier |
| `status` | `draft`, `reviewed` or `stable`. Only `reviewed` and `stable` emit without a warning |
| `owner` | who answers for the entry |
| `targets` | non-empty subset of `claude-code`, `codex`, `antigravity`, `gemini-cli`, `agents` |
| `runtime` | required block, below |
| `permissions` | required block, below |
| `references` | list of files under `references/`. Every one must be linked from the body |
| `check` | one command, exit 0 means the entry works, 77 means skipped |
| `measurement` | required block, below. `status`, `method`, `with`, `without`, `date` |

### runtime, required

The format the ecosystem ships has no place to say what a skill needs to run. That omission is the single most common way a skill breaks on a second host: it works where the packages happen to be installed and fails at the first import everywhere else.

```json
"runtime": {
  "interpreter": "python3",
  "packages": ["pypdf>=4", "pdfplumber>=0.11"],
  "system": ["poppler-utils"],
  "network": false,
  "notes": "one sentence on what breaks without these"
}
```

`packages` may be empty. The key may not be missing. The emitter writes a summary into `compatibility`, which is the one portable frontmatter field meant for this, and the full block into the metadata map and the sidecar.

### required and optional dependencies

Everything under `packages` and `system` is required: without it the entry cannot do its job, so `install` skips the entry and prints the `pip install` line, and `doctor` puts it in the no column and exits 1. An entry that still works, in a reduced form, without something declares that thing under `optional`, with the same two keys:

```json
"optional": {
  "packages": [],
  "system": ["poppler-utils (pdftoppm), OCR path only", "tesseract, OCR path only"]
}
```

An optional dependency never stops anything. `install` installs the entry and prints one `note` line naming what is missing and that the entry runs without it; `doctor` keeps the entry in the yes column, spells out the reduced form, and still exits 0. Skipping the whole entry because an extra is absent hides the most useful thing in the library from a machine that could run most of it, which is the opposite of what this format is for. `notes` must say what the reduced form cannot do, because that line is where a reader learns the cost.

### what a tool does when it cannot run

A script named in `exec` is run by a model that cannot read a traceback, so the script carries the contract:

| code | meaning |
| --- | --- |
| 0 | the command did its work |
| 2 | the input is wrong: no file at that path, not a file, unreadable, or not the format the command needs |
| 77 | a package the entry declares under `runtime` is not installed here |

Both failures print one line on stderr naming the path or the package, and the package case prints the `pip install` line the entry's own `runtime.packages` implies, so the tool and the entry's `check` cannot drift apart. A missing package exits 77 because the entry cannot run on this host; a bad input exits 2 because the host is fine and the path is not. `tests/test_entry_failures.py` runs each shipped script this way and fails on a traceback.

### permissions, required, default deny

```json
"permissions": {
  "filesystem": "read",
  "network": false,
  "exec": ["python3 scripts/pdf_tool.py"],
  "credentials": [],
  "justification": "empty when nothing is granted beyond read"
}
```

`filesystem` is `none`, `read` or `read-write`. `network: true` requires a `justification` of at least 20 characters. `exec` entries must name a script inside the entry. `credentials` names anything the skill expects to find in the environment, and an entry asking for one is reviewed by a person, not the validator.

### measurement, required

Every entry states the with/without comparison behind it, or says it has none.

```json
"measurement": {
  "status": "unmeasured",
  "method": "five PDF tasks run twice, with and without the entry, comparing tool calls and corrections",
  "with": "",
  "without": "",
  "date": ""
}
```

`status` is `measured` or `unmeasured`. A `measured` entry needs `with`, `without` and a `date` in `YYYY-MM-DD`, and `sigilpack bench record` is what writes them from a scored run; nobody types a pass rate. An `unmeasured` entry needs a `method` saying how it will be measured, and the word `unmeasured` is written into `PERMISSIONS.md` and into the metadata of every emitted artefact. The cost side is not stored here at all: `sigilpack measure` computes it from the files on every run, so a size cannot drift away from the entry that has it. The validator fails a missing block; it warns on an unmeasured one. Shorter is not cheaper: a December 2026 market study found skills shortened by up to 54 percent cost the same or more per task, so no entry may imply a saving it has not measured.

## body.md

1. Starts with `# <Title>`. No frontmatter: the emitter owns the frontmatter.
2. Under 500 lines and under 24,000 bytes. Over 24,000 the Antigravity preload truncates from the bottom, silently, and the tail of the procedure disappears.
3. Opens with when to use it and when not to. Two lines each.
4. States the exit: how the model knows the job is done.
5. Points to `references/` for anything longer than a screen, and to `scripts/` for anything a program does better than prose.
6. No absolute paths, no home directories, no host-specific syntax outside a line marked for that host.
7. Never instructs the model to fetch a URL, install a package, or read a credential unless `permissions` and `runtime` say so.

## Plugins

A plugin is a pack of skills with its own manifest, its own permission ceiling and its own check. It lives at `plugins/<name>/`, and `name` in the manifest matches the directory, as it does for a skill:

```
plugins/<name>/
  plugin.json       name, version, description, license, status, owner, targets, skills, permissions, check, basis
  skills/<name>/    the same shape as a core skill
```

Rules the validator enforces:

- `plugin.json` carries every key above. `name` is kebab-case and matches the directory.
- `skills` lists at least two entries, each existing and non-empty. A listed skill that does not load fails the build.
- `permissions` is a ceiling, not a wish: a skill's filesystem rank may not exceed the plugin's, its network need must be granted by the plugin, and its `exec` and `credentials` entries must be a subset of the plugin's. A plugin granting network access states a justification.
- `basis` lists at least two sources, each with a `url` starting `http`, a `title`, a `used_for` and the `read` date. A role or a standard that cannot be pointed at does not go in.
- `check` is one command that exercises the pack. It is run by `sigilpack test`.
- A skill's `plugin:` field does not exist. Membership is the directory, and the emitter writes `sigilpack.plugin` into the metadata of every artefact, so the fact is stated once.
- A pack's own tighter ceilings (its check may enforce a shorter body or description than the core) live in that check, not in the core format. The core ceilings are the floor; a pack may be stricter, never looser.
- Every skill in the pack is held to the same body, description, reference, runtime, permission and measurement rules as a core skill, and every emitted artefact is checked per target, including the per-plugin manifest.

A pack may add skills without touching the core. Nothing outside `plugins/<name>/` changes.

## The CLI

`pyproject.toml` declares the package and the console script. The same code runs from a checkout with `python3 -m sigilpack <command>`.

| Command | What it does |
| --- | --- |
| `sigilpack list` | core skills and packs, with a one-line summary each |
| `sigilpack show <name>` | one skill or plugin contract as JSON |
| `sigilpack validate` | source, plugin layer and every target; `--plugin <name>`, `--target <t>`, `--strict`, `--budget`, `--json` |
| `sigilpack emit` | writes `dist/<target>/`; `--check` fails when dist is stale |
| `sigilpack check` | checks study run records |
| `sigilpack test` | runs every skill and plugin `check`, reports pass, skip or fail |
| `sigilpack install` | puts the entries into a host's skill directory: `--target`, `--scope project\|user`, `--dir`, `--entry`, `--dry-run`, `--all`, `--force` |
| `sigilpack uninstall` | removes exactly the files install wrote, from the manifest it left |
| `sigilpack doctor` | what this machine is missing, which entries cannot run and why, the host it found, and what it will and will not touch |
| `sigilpack measure` | writes the exact cost of every entry and target to `measurements/cost.json` and `docs/measurements.md`; `--check` fails when the page is stale |
| `sigilpack bench run` | one turn per fixed task, with and without the entry, scored by deterministic checks; needs an API key and exits 77 without one |
| `sigilpack bench record` | writes a scored result into the entry's `measurement` block |
| `sigilpack rename` | `--check` lists every file that mentions the project name; `--to NEW` moves the ones it owns |

## What install guarantees

`install` writes the same bytes emit writes, into the directory the host loads from, and nothing else:

- The host is detected from the directory (`CLAUDE.md`, `.claude/`, `AGENTS.md`, `.agents/`, `.gemini/`, `.antigravity/`) or named with `--target`. Where no host matches, or more than one does, it stops and asks rather than guessing.
- An entry whose declared `runtime` is not met on this machine is skipped and the reason is printed with the `pip install` line, because an entry that installs and cannot run is worse than one that is not there. `--all` installs it anyway, and `doctor` reports it either way.
- `--dry-run` prints every path it would write and writes nothing.
- It refuses to overwrite an entry directory it did not create unless `--force` is passed.
- It writes a manifest at the install root, `.sigilpack-install.json`, naming every file it wrote. `uninstall` removes exactly those files, prunes the directories that became empty, and leaves anything else alone.
- It never edits host settings, `AGENTS.md`, `CLAUDE.md`, a plugin manifest, or any file outside the install root.

## What emit guarantees

- Only the six portable frontmatter fields leave the repo: `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`. Host-only fields are dropped, never passed through, because claude.ai uploads and the Skills API reject them with a hard error instead of ignoring them.
- The body is copied byte for byte. Nothing rewrites the instructions.
- Each target gets its own manifest, its own directory layout, and a sidecar `.sigilpack.json` holding the full contract.
- `PERMISSIONS.md` is written next to every emitted skill so a reviewer can see what it touches without reading the contract.

## What emit refuses

- A skill whose `runtime` or `permissions` block is missing.
- A skill whose description is over 1,024 characters, or whose body is over 24,000 bytes or 800 lines.
- A skill whose `references` do not exist, or are linked nowhere.
- A skill with `status: draft` when `--strict` is set. Draft entries emit with a warning by default.
- A plugin whose skills ask for more than the plugin grants.
- A plugin with no basis, or a basis entry with no URL.
