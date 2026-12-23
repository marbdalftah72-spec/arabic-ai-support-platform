"""Local, reproducible sanity benchmark — not a quality leaderboard.

Run from the repository root:

    python3 benchmarks/local_benchmark.py

What this measures, honestly:
- Wall-clock latency of SupportEngine.ask() on THIS machine, over the
  bundled demo knowledge base (data/demo_kb.json, invented sample data).
- How often asking each demo FAQ question verbatim returns a cited answer
  whose top citation is that same FAQ entry. Because the question text comes
  from the knowledge base itself, this is a self-retrieval sanity check,
  NOT an accuracy benchmark: it cannot estimate performance on real
  customer wording, dialects, typos, or a production knowledge base.

No number printed here is a published result. Latency depends on the
machine, Python version, and load; always report those alongside any
figure you quote (see docs/BENCHMARKS.md).
"""
import json
import platform
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from support_platform import SupportEngine  # noqa: E402
from support_platform.kb import ingest_faq_json  # noqa: E402

REPEATS = 20


def main() -> int:
    kb_path = ROOT / "data" / "demo_kb.json"
    raw = kb_path.read_text(encoding="utf-8")
    faq = json.loads(raw)["faq"]
    passages = ingest_faq_json(raw, source="data/demo_kb.json")
    engine = SupportEngine(passages)

    latencies_ms = []
    decisions = {}
    self_hits = 0
    for entry in faq:
        answer = None
        for _ in range(REPEATS):
            start = time.perf_counter()
            answer = engine.ask(entry["question"], session_id="benchmark")
            latencies_ms.append((time.perf_counter() - start) * 1000)
        decisions[answer.decision] = decisions.get(answer.decision, 0) + 1
        if answer.citations and answer.citations[0].title == entry["question"]:
            self_hits += 1

    latencies_ms.sort()
    p95 = latencies_ms[min(len(latencies_ms) - 1, int(0.95 * len(latencies_ms)))]
    print(f"python: {platform.python_version()}  platform: {platform.platform()}")
    print(f"demo FAQ entries: {len(faq)}  passages indexed: {len(passages)}")
    print(f"ask() calls timed: {len(latencies_ms)} "
          f"({len(faq)} questions x {REPEATS} repeats, in-process, no HTTP/SQLite)")
    print(f"latency ms: median={statistics.median(latencies_ms):.3f} "
          f"p95={p95:.3f} max={latencies_ms[-1]:.3f}")
    print(f"decisions on verbatim demo questions: {decisions}")
    print(f"self-retrieval sanity: {self_hits}/{len(faq)} top citations match "
          f"the source FAQ entry (sanity check only, not accuracy)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
