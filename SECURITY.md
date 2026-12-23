# Security Policy

## Reporting a vulnerability

Please do **not** report a security problem in a public issue, discussion, or
pull request.

Report it privately through GitHub instead: open the repository's
**Security** tab and choose **Report a vulnerability** (private vulnerability
reporting), or contact the maintainer privately through GitHub if that option
is unavailable.

A useful report includes:

- The affected file or endpoint (for example `support_platform/server.py` or
  `POST /api/ingest`) and the version or commit you tested.
- Steps to reproduce, with the smallest input that triggers the problem.
- The impact you observed: what data or behaviour was exposed or changed.
- Any suggested fix, if you have one.

Do not include real customer data, real phone numbers or email addresses, API
keys, or other secrets in a report. Use clearly invented demo data, like the
labeled demo knowledge base in `data/demo_kb.json`.

## Scope

This platform is pure Python (standard library only) with a single-process
HTTP server and SQLite persistence. Reports in scope include, for example:

- Injection or unsafe handling in knowledge-base ingestion (FAQ JSON, CSV,
  Markdown, plain text) or in the JSON API endpoints.
- Exposure of captured leads, conversations, or escalation records through
  the admin dashboard or API.
- Cross-site scripting through ingested passages, citations, or the
  embeddable chat widget (`web/widget.js`).
- Authentication or access-control problems if the dashboard is exposed
  beyond a trusted local network.

Out of scope: the bundled demo knowledge base contains invented business
details by design, and retrieval answers are extractive citations from the
knowledge base — a wrong or missing answer caused by knowledge-base coverage
is a quality issue for a public issue, not a vulnerability.

## Handling

Reports are reviewed by the maintainer, who will confirm the issue, work on a
fix, and credit the reporter in the fix commit or release notes unless the
reporter prefers to stay anonymous. Please give the maintainer a reasonable
chance to fix the problem before disclosing it publicly.

## Good practice for deployments

- The bundled server is intended for a small business site or an internal
  tool, not a multi-tenant public backend (see "Honest scope" in the README).
- Do not expose the admin dashboard or the leads/escalations endpoints to the
  public internet without your own access control in front of them.
- Replace the demo knowledge base with real help content before production
  use, and keep captured contact details out of public repositories and logs.
