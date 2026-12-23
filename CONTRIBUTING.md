# Contributing to Arabic AI Customer-Support Platform

Thanks for taking the time to contribute. This guide explains how to propose
a change that can be reviewed and merged without needless back-and-forth.

This project is a retrieval-based Arabic customer-support platform written in
pure Python (standard library only): Arabic-aware normalization, a hand-written
TF-IDF index, answers copied from retrieved passages with citations, and
human-escalation rules. It is not a trained language model, and contributions
should preserve that grounded, citation-first design.

## Ways to contribute

Code is not the only way to help:

- **Report a bug** — especially wrong citations, missed escalations, or Arabic
  normalization cases that retrieve the wrong passage.
- **Suggest an improvement** — describe the problem and the user need before
  proposing a solution.
- **Improve documentation** — fix unclear steps, add a worked example, or
  clarify an honest-scope limit.
- **Add tests** — a failing test that pins real behaviour is a valuable
  contribution on its own.
- **Review a pull request** — reproduce the reported problem, check the
  citations in any sample answer, and say what you observed.

Look for issues labelled `good first issue` or `help wanted` for a scoped
starting point. Comment on the issue before starting so work is not duplicated.

## Before you write code

- Small fixes (typos, obvious bugs, documentation): open a pull request directly.
- New features, API changes, or anything that changes answer, citation, or
  escalation behaviour: open an issue first so the approach can be agreed.
- Search existing issues and pull requests first to avoid duplicating work.

## Development setup

No external packages and no API keys are required.

```bash
git clone https://github.com/marbdalftah72-spec/arabic-ai-support-platform.git
cd arabic-ai-support-platform
python3 -m support_platform.cli demo
python3 -m support_platform.cli ask "ما مواعيد العمل؟"
python3 -m unittest discover -s tests
```

Optional local server:

```bash
python3 -m support_platform.cli serve   # http://127.0.0.1:8765/
```

Examples:

```bash
python3 examples/quickstart.py
python3 examples/ingest_markdown.py
```

## Project layout

```text
support_platform/
  normalize.py   Arabic/English normalization + tokenization
  tfidf.py       TF-IDF index + cosine search, from scratch
  kb.py          FAQ/Markdown/CSV/text ingestion + chunking
  engine.py      cited answers, escalation rules, lead capture
  store.py       SQLite persistence
  analytics.py   dashboard metrics + KB gap report
  server.py      stdlib HTTP server + JSON API
  cli.py         demo / ask / ingest / stats / serve
web/             RTL admin UI, widget demo page, widget.js, styles
data/demo_kb.json  labeled demo knowledge base
tests/           unit and integration tests
```

## Making a change

1. Fork the repository and clone your fork.
2. Add this repository as `upstream` and start from an up-to-date `main`.
3. Create one branch for one topic, for example `fix/arabic-normalization`
   or `feat/kb-gap-report`.
4. Make the smallest change that solves the problem. Do not mix unrelated
   refactoring or reformatting into a feature or fix.
5. Add or update tests for every behaviour change.
6. Run the full suite before opening a pull request:

   ```bash
   python3 -m unittest discover -s tests
   ```

## Design rules that must not regress

- **Standard library only.** Do not add an external dependency without an
  issue that explains why the standard library cannot do the job.
- **Cited answers only.** Every factual sentence in an answer must come from
  a retrieved passage and carry its citation. If the knowledge base does not
  contain the answer, the system must say so and escalate — never invent
  prices, policy, or facts.
- **Escalation stays explicit.** Human requests, low retrieval confidence,
  sensitive topics, negative sentiment, and repeated unanswered questions
  route to a human queue with a priority.
- **Arabic first, honestly scoped.** Normalization changes need Arabic test
  cases (letter variants, diacritics/tatweel, Eastern-Arabic numerals).
  Demo data stays clearly labelled as demo data.
- **No secrets or personal data** in code, tests, issues, or pull requests.
  Use invented example contacts only.

## Reporting a bug

A good bug report contains:

- a clear title and a short description of expected vs. actual behaviour;
- the smallest self-contained reproduction you can make (the exact question,
  the knowledge-base passage involved, and the command or API call);
- the full traceback, if an exception was raised;
- your operating system and Python version;
- for retrieval bugs, the citation the system returned and the passage you
  expected it to return.

Please search existing issues first so duplicates can be linked instead of
reopened.

## Suggesting a feature

Describe, in this order:

1. the problem or user need (motivation first);
2. the behaviour you want, in as much detail as you can;
3. a short example — an input question and the cited answer or escalation
   you would expect;
4. how it fits the design rules above, especially citations and escalation.

## Commit messages

Use a short imperative summary, optionally with a type prefix:

```text
fix: unify Arabic letter variants before TF-IDF indexing
feat: add knowledge-base gap terms to analytics
docs: clarify demo-data scope in README
test: pin escalation on repeated unanswered questions
```

Every commit should build and pass the tests on its own.

## Pull request checklist

- [ ] One topic only; the title says what changed and why.
- [ ] Linked issue, if one exists (`Fixes #123`).
- [ ] Tests added or updated, and `python3 -m unittest discover -s tests` passes.
- [ ] Sample input/output included for any answer, citation, or escalation change.
- [ ] Documentation updated if visible behaviour changed.
- [ ] No new external dependency, secret, or personal data.
- [ ] Self-review done: no unrelated files or formatting churn.

## Review expectations

- Reviews focus on correctness, citations, escalation safety, tests, and
  honest scope — in that order.
- Answer every review comment with a commit or an explanation.
- Keep the pull request short and focused; split it if it grows.
- If a change is not ready for review, open it as a draft pull request.

## Security

Do not report a security problem in a public issue. Contact the maintainer
privately through GitHub instead, with enough detail to reproduce it and
without including real customer data.

## Conduct

Be respectful and specific. Critique code and evidence, not people. Assume
good faith, explain your reasoning, and help first-time contributors finish
their first change.
