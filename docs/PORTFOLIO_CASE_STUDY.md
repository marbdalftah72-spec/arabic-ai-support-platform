# Portfolio Case Study — Arabic AI Customer-Support Platform

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-222222?logo=githubpages&logoColor=white)

This page is the portfolio-ready case study for this project. The live
portfolio site is at
[marbdalftah72-spec.github.io/portfolio](https://marbdalftah72-spec.github.io/portfolio/)
(repository: [portfolio](https://github.com/marbdalftah72-spec/portfolio)),
and this repository is the source behind the project card there.

![Project cover](../images/01_cover.png)

## The problem

Small Arabic-speaking businesses answer the same customer questions all
day — opening hours, prices, booking, delivery — while generic chatbots
either do not handle Arabic well or invent answers the business never
gave. A wrong price or policy quoted by a bot is worse than no bot.

## What I built

A complete customer-support platform in pure Python (standard library
only — no external packages, no API keys):

- **Knowledge-base ingestion** — FAQ JSON, CSV, Markdown and plain text,
  with sentence-aware chunking, overlap and hash-based deduplication.
- **Retrieval from scratch** — Arabic-aware normalization (letter-variant
  unification, diacritic/tatweel removal, Eastern-Arabic numerals, light
  stemming, Arabic + English stopwords) feeding a hand-written TF-IDF
  index with cosine search and per-term score explanations.
- **Answers with citations** — every factual sentence is copied from a
  retrieved passage and marked with its source. If the knowledge base
  does not contain the answer, the system says so and escalates instead
  of inventing one.
- **Human-escalation rules** — explicit human requests, low retrieval
  confidence, sensitive topics, negative sentiment and repeated
  unanswered questions route to a human queue with a priority.
- **Lead capture** — pricing, booking, demo and purchase intents ask for
  a phone number or email and store validated, deduplicated contacts.
- **Analytics dashboard** — resolution and escalation rates, average
  confidence, leads by intent, satisfaction, daily volume and a
  knowledge-base gap report.
- **Arabic RTL admin UI + embeddable widget** — a dependency-free
  vanilla-JavaScript chat bubble that drops into any page.
- **SQLite persistence** — passages, conversations, cited messages,
  leads, escalations and feedback.

![Retrieval pipeline](../images/02_pipeline.png)

![Escalation and leads](../images/03_escalation_leads.png)

![Analytics dashboard](../images/04_analytics.png)

## Engineering choices worth noting

- **Extractive, not generative.** Answers are quoted from retrieved
  passages with citations, so the platform cannot invent prices or
  policy. That trade-off is deliberate and documented in the README's
  honest-scope section.
- **No dependencies.** The TF-IDF index, Arabic normalization, HTTP
  server and persistence layer are all standard-library Python, so the
  project runs anywhere Python 3 runs with a single command:
  `python3 -m support_platform.cli serve`.
- **Tested behaviour.** The suite runs with
  `python3 -m unittest discover -s tests` and covers normalization,
  retrieval, escalation rules, lead capture and the HTTP API.

## Honest scope

- The bundled knowledge base in `data/demo_kb.json` is labeled demo data
  with invented business details; real help content replaces it before
  production use.
- Retrieval quality depends on knowledge-base coverage and wording.
- Single-process stdlib HTTP server and SQLite: right for a small
  business site or an internal tool, not a multi-tenant SaaS backend.

## Links

- Portfolio site: https://marbdalftah72-spec.github.io/portfolio/
- This repository: https://github.com/marbdalftah72-spec/arabic-ai-support-platform
- Architecture notes: [ARCHITECTURE.md](ARCHITECTURE.md)
- API reference: [API.md](API.md)
- GitHub profile: https://github.com/marbdalftah72-spec

## Copy-ready portfolio card

Drop this card into the portfolio site to link back to this case study:

```html
<article class="project-card">
  <img src="https://raw.githubusercontent.com/marbdalftah72-spec/arabic-ai-support-platform/main/images/01_cover.png"
       alt="Arabic AI Customer-Support Platform cover">
  <h3>Arabic AI Customer-Support Platform</h3>
  <p>Arabic-first support platform in pure Python: hand-written TF-IDF
     retrieval, cited answers, human escalation, lead capture and an
     RTL admin dashboard with an embeddable chat widget.</p>
  <p>
    <a href="https://github.com/marbdalftah72-spec/arabic-ai-support-platform">Repository</a> ·
    <a href="https://github.com/marbdalftah72-spec/arabic-ai-support-platform/blob/main/docs/PORTFOLIO_CASE_STUDY.md">Case study</a>
  </p>
</article>
```
