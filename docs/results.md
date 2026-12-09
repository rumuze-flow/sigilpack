# Results

What a skill actually changed, with the transcripts. Every run below came from `sigilpack bench run`,
which asks a model the same task twice: once with the entry's body as the system prompt, once with no
system prompt, then scores both against deterministic checks written in `bench/tasks.json`.

The numbers are only as good as those checks, so the page shows the checks, the raw output on both
sides, the model that answered and the tokens it cost. Read the outputs before you trust the pass rates.

## No run has been published yet

Nothing here is a measurement, so nothing here is a claim. The harness, the task set and the scoring
exist; what does not exist is a model to run them against, and a pass rate invented without one would be
worse than this paragraph.

To produce the first run, with a key for either provider:

```
export ANTHROPIC_API_KEY=...        # or OPENAI_API_KEY
python3 -m sigilpack bench run --provider anthropic --model <model-id>
python3 tools/build_results.py      # renders this page from bench/results/
python3 -m sigilpack bench record bench/results/<file>.json   # writes the number into each skill.json
```

A dry run (`--dry-run`) checks the plumbing and is never published here.
