# Lecture QA and RAG pattern

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)

The same retrieval engine that answers support questions can answer
questions over lecture notes, because both tasks share one contract:
**answer only from retrieved source passages, cite them, and escalate
when the sources cannot support an answer.** This page maps that
pattern onto this repository; the runnable version is
[`examples/lecture_qa_rag.py`](../examples/lecture_qa_rag.py).

## The three contracts

| Contract | In this repository |
|---|---|
| Grounding | Answers are extractive: every factual sentence is copied from a retrieved passage and marked `[1]`, `[2]` (see the README, "Answers with citations"). |
| Coverage | Low retrieval confidence routes to the human queue instead of inventing an answer; the example includes a question the notes cannot answer so you can see the escalation decision. |
| Provenance | Each citation carries the passage title and source, so a lecture section can be opened and checked against the answer. |

## Pipeline

1. **Ingest** — lecture notes in Markdown: headings become passage
   titles (`examples/ingest_markdown.py`), with sentence-aware
   chunking, overlap and hash-based deduplication.
2. **Index** — Arabic-aware normalization (letter-variant unification,
   diacritic/tatweel removal, light stemming) feeding the hand-written
   TF-IDF index in `support_platform/tfidf.py`.
3. **Retrieve and answer** — cosine search over sparse TF-IDF vectors,
   then a cited extractive answer, or escalation when confidence is
   too low.

## Honest scope

This is retrieval-augmented answering in its extractive form: TF-IDF
retrieval plus cited copying, with **no generative language model**.
That is a deliberate trade-off — answers cannot go beyond the notes,
which is exactly what makes them checkable, and also what limits them
to material the notes actually contain. The lecture passages in the
example are short illustrative data written for that file, not real
course material.

## Related guides

- [Quickstart](QUICKSTART.md) — seed the demo knowledge base and ask
  your first Arabic question.
- [Architecture](ARCHITECTURE.md) — how normalization, TF-IDF
  retrieval, cited answers and escalation fit together.
- [API reference](API.md) — `POST /api/ask` and `POST /api/ingest`
  expose the same flow over HTTP/JSON.
