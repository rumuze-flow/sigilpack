# Examples

Two things to run, both against a scratch copy of the repository so nothing here changes your tree:

```bash
bash examples/run.sh
```

That command copies the tree to a temporary directory, adds the example skill and the example pack, validates the result, installs it into a scratch host, runs what it installed, uninstalls, and deletes the scratch copy.

What the two examples show:

| Example | Shape | What it demonstrates |
| --- | --- | --- |
| [`hello-skill/`](hello-skill/) | a core skill | the smallest complete entry: contract, body, a script that does the work, a selftest, and a bench task |
| [`mini-pack/`](mini-pack/) | a plugin | a pack with two skills, its own permission ceiling, its own check, and a basis with a URL and a read date for each source |

## Use one as a template

Copy `hello-skill/` to `skills/<your-name>/`, change the `name` to match the directory, rewrite the description and the body, then:

```bash
python3 -m sigilpack validate     # names anything missing
python3 -m sigilpack emit
python3 -m sigilpack test
```

`validate` fails an entry with no task in `bench/tasks.json`, so add one. `SPEC.md` has every rule; `CONTRIBUTING.md` has the review bar.

For a pack, copy `mini-pack/` to `plugins/<your-name>/` and give it its own `plugin.json`: at least two skills, a permission ceiling its skills cannot exceed, a `check` command, and a `basis` of at least two sources with a URL and the date each was read.

## Why these are not in `skills/` and `plugins/`

They are teaching material, not shipped entries. `run.sh` adds them to a scratch tree so the validator sees them, and the repository you cloned keeps its own fourteen entries. The tree the package ships (`sigilpack/tree/`) is generated from `skills/` and `plugins/` only, so the examples stay out of what users install.
