## What this changes

<!-- One paragraph. What was wrong or missing, and what this does about it. -->

## Which kind of change

- [ ] fix: something was wrong
- [ ] feat: something new (an entry, a command, a target)
- [ ] docs
- [ ] test
- [ ] build, ci or chore

## The checks

- [ ] `python3 -m sigilpack validate` passes (0 failed)
- [ ] `python3 -m sigilpack test` passes
- [ ] `python3 tools/emit.py --check` and `python3 -m sigilpack measure --check` pass
- [ ] `python3 tools/build_tree.py --check` passes
- [ ] `python3 -m unittest discover -s tests` passes
- [ ] a new entry has a task in `bench/tasks.json` and a `check` that exits 0 here
- [ ] a new script exits 2 on a bad input and 77 on a missing declared package, and has a case in `tests/`

## What a reviewer should look at

<!-- The one thing you are least sure about. -->
