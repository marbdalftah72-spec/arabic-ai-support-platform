# Benchmarks — what is measured, and what is not claimed

This project publishes **no accuracy, latency, or throughput benchmark
results**. There is no held-out evaluation set, no production traffic data,
and no comparison against other systems in this repository, so any such
number would be invented. This page exists to keep that boundary explicit
and to give a reproducible way to measure locally.

## What you can measure locally

```bash
python3 benchmarks/local_benchmark.py
python3 -m unittest discover -s tests
```

`benchmarks/local_benchmark.py` (standard library only, like the rest of
the project) reports, on your machine:

- in-process `SupportEngine.ask()` latency (median / p95 / max) over the
  bundled demo knowledge base, excluding HTTP and SQLite;
- the decision mix (answered vs. escalated) for the demo FAQ questions
  asked verbatim;
- a self-retrieval sanity check: how often the top citation for a demo
  question is that question's own FAQ entry.

## Why these are not quality benchmarks

- The demo knowledge base (`data/demo_kb.json`, 18 entries) is invented
  sample data, clearly labeled in the file itself. Results on it say
  nothing about a real business knowledge base.
- Asking a question copied from the knowledge base leaks the answer's
  wording into the query. Real customers paraphrase, use dialect, and make
  typos; retrieval quality there depends on knowledge-base coverage and
  wording, as the README's "Honest scope" section states.
- Latency figures are only meaningful with the machine, Python version,
  knowledge-base size, and load stated next to them. The script prints the
  Python version and platform for exactly that reason; do not quote a
  latency number without them.
- Test count is a correctness signal, not a performance one. Verified on
  2026-12-23: the suite runs **67 tests, all passing**
  (`python3 -m unittest discover -s tests`). An older inline comment in
  the README still says 62; the 67 figure here and in the README's
  documentation section is the current one.

## If you run a real evaluation

Use questions written independently of the knowledge base (ideally real,
anonymized customer questions), label the expected passage or escalation
for each, and report: dataset size and source, knowledge-base size,
answer/escalation rates, top-1 citation correctness, and the exact
commands and environment. Until such an evaluation exists, the honest
claim for this system is the architectural one already in the README:
answers are extractive and cited, and unanswerable questions escalate
instead of being invented.
