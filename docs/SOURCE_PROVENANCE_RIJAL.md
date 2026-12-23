# Source Provenance — Lessons from Rijal al-Isnad

![Provenance: Cited Answers](https://img.shields.io/badge/Provenance-Cited_Answers-11998e?logo=python&logoColor=white)

This platform answers from retrieved knowledge-base passages and attaches a
citation to every drafted answer. That design choice — *no claim without a
traceable source* — is the same discipline behind a separate project by the
same author, **Rijal al-Isnad**: an Arabic reference work mapping the
narrators of *Taqrib al-Tahdhib*, completed at 8,484 narrators across
16,968 pages (two pages per narrator: a relationship map and a details
page). Rijal al-Isnad is not part of this repository; this note records how
its provenance discipline maps onto this codebase, so contributors keep the
citation chain intact when they extend the platform.

## The isnad analogy, mapped to this code

In hadith scholarship, an *isnad* is the chain of transmitters linking a
report back to its source, and *rijal* literature evaluates each link. The
equivalent chain here is:

| Rijal concept | This platform |
|---|---|
| Report (matn) | The drafted answer text returned to the user |
| Chain (isnad) | Question -> retrieved passage -> source document -> ingestion record |
| Narrator evaluation | Passage/source checks before a passage may support an answer |
| Weak or broken chain | Low retrieval confidence -> human escalation instead of guessing |
| Cross-checking routes | Multiple retrieved passages cited together, not one silent source |

## Where the chain lives in the code

- `support_platform/engine.py` — answer drafting with citations, lead
  capture, and human-escalation rules. A `Citation` carries the passage id,
  title, and source; the answer decision is `answered` or `escalate`.
- `support_platform/kb.py` — knowledge-base ingestion (FAQ JSON/CSV,
  Markdown, plain text) that creates the passages citations point back to.
- `support_platform/tfidf.py` — the TF-IDF retrieval that ranks passages;
  its score is a relevance signal, never a truth guarantee.
- `support_platform/store.py` — SQLite persistence for conversations,
  leads, and escalations, so an escalated chain can be audited afterwards.

## Contributor checklist (keep the chain unbroken)

1. Every user-visible factual claim must trace to a cited passage. If no
   passage supports it, escalate — do not fill the gap with generated text.
2. Citations must keep passage id, title, and source together; never render
   an answer with a citation marker whose target was dropped.
3. Ingested content keeps its origin: record where each document came from
   so a citation can be followed back to the original file.
4. Demo data stays labelled as demo data. The bundled demo knowledge base
   is invented example content, not a verified source.
5. Confidence thresholds are part of the chain: lowering an escalation
   threshold weakens every answer, so change it only with tests showing
   the effect on answered vs. escalated questions.
6. When sources disagree, surface both citations and escalate rather than
   silently picking one.

## Honest scope

The analogy is methodological, not a claim of equivalence: ranking FAQ
passages with TF-IDF is not narrator criticism, and a citation here proves
*where the text came from*, not that the source itself is correct. Source
quality remains the operator's responsibility when building a knowledge
base. What the discipline guarantees is auditability — any answer can be
walked back, link by link, to the passage and document that produced it.
