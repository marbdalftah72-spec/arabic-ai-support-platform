# Evaluation Protocol — Retrieval Quality, Measured Honestly

[![Companion: ele261-workbench](https://img.shields.io/badge/Companion-ele261--workbench-181717?style=flat-square&logo=github&logoColor=white)](https://github.com/marbdalftah72-spec/ele261-workbench)

This platform makes no benchmark accuracy claim today (see
`docs/MODEL_CARD.md`): retrieval quality depends on knowledge-base coverage
and wording. This page defines how to measure that quality on your own
content before production use, so any future number reported for this
system is reproducible and honestly conditioned.

The discipline is adapted from the companion repository
[ele261-workbench](https://github.com/marbdalftah72-spec/ele261-workbench)
(automated industrial defect detection: image processing, dataset
protocol, preprocessing and unified evaluation), whose unified evaluation
protocol selects thresholds on a Validation split only, freezes them, and
opens the Final Test exactly once. The same three rules apply here, with
questions instead of images.

## 1. Build a question set (before tuning anything)

- Write questions the way customers actually phrase them — Arabic,
  English, and dialect forms you expect — **not** copied from knowledge-base
  wording. A question copied from the passage it should retrieve measures
  memorization of your own text, not retrieval.
- For each question, record the expected outcome in advance:
  the passage that should be cited, or `escalate` when the knowledge base
  has no answer.
- Include the hard cases on purpose: out-of-scope questions, sensitive
  topics that must escalate (legal, medical emergency, payment dispute,
  refund), explicit requests for a human, and questions whose answer
  exists but is phrased with synonyms absent from the knowledge base.
- Keep customer data out of the set: synthetic or anonymized questions
  only, never real names, phone numbers, or order details.

## 2. Split: validation for tuning, final for reporting

1. Split the set into a **validation** part and a **final** part before
   running anything.
2. Tune only on validation: the answer threshold (default `0.16`), the
   knowledge-base wording, and the keyword lists. This mirrors the
   workbench rule that thresholds are selected on Validation and then
   frozen.
3. Freeze the configuration — threshold, knowledge-base version, and code
   version — and write it down.
4. Run the final part **once** with the frozen configuration. If the
   result disappoints, the honest move is a new question set and a new
   cycle, not re-tuning against the final questions.

## 3. What to count

Report counts with their denominators, never a bare percentage:

| Outcome | Meaning |
|---|---|
| Answered, right citation | The cited passage is the one you would have sent |
| Answered, wrong passage | A confident answer quoting the wrong passage — the most serious failure |
| Escalated, correctly | No answer existed, or a sensitive/human rule fired as intended |
| Escalated, unnecessarily | The answer existed but scored below threshold or a keyword rule misfired |
| Answered, should have escalated | A sensitive or out-of-scope question received an answer instead of a human |

Also record, per run: number of questions, Arabic/English split, the
frozen threshold, and the knowledge-base version. A result without those
conditions is not comparable to any later result.

## 4. Inspect the errors, by category

Group every failure before changing anything:

- **Synonym gap** — TF-IDF is lexical; the question used words the
  knowledge base never contains. Fix the knowledge-base wording or accept
  the escalation; do not lower the threshold to chase one question.
- **Threshold trade-off** — wrong-passage answers versus unnecessary
  escalations move in opposite directions as `answer_threshold` changes.
  Choose the operating point on validation, with both counts visible.
- **Keyword misfire** — escalation, sentiment, and intent rules are
  substring lists; negation and dialect forms outside the lists are not
  understood. Log the exact phrase that fired.

## 5. Reproducibility record (copy per evaluation run)

```text
Date:
Knowledge base (file + version):
Question set (count, Arabic/English split, validation/final split):
Frozen answer_threshold:
Code version (commit):
Outcomes: right citation __/__ · wrong passage __/__ ·
  correct escalation __/__ · unnecessary escalation __/__ ·
  should-have-escalated __/__
Notes (error categories seen):
```

The system is deterministic — the same knowledge base and question always
produce the same ranking, answer, and citations — so a recorded run can be
replayed exactly with `python3 -m support_platform.cli ask "..."` per
question, and the behaviour test suite
(`python3 -m unittest discover -s tests`) must still pass before any
evaluation number is reported.

## What this protocol does not claim

- No accuracy figure exists for this platform until a run like the above
  is recorded with its conditions; this page is the method, not a result.
- The demo knowledge base (`data/demo_kb.json`, 18 labeled demo entries)
  is not an evaluation corpus: its invented business details measure
  nothing about a real deployment.
- The companion workbench evaluates image defect detection; nothing here
  adds image, OCR, or screenshot handling to this text-only platform.
