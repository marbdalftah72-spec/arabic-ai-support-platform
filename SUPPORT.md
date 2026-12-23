# Support

Thanks for using the Arabic AI Customer-Support Platform. This page explains
where each kind of question belongs so it reaches the right place. For how to
propose a change, start with [CONTRIBUTING.md](CONTRIBUTING.md); for how we
treat each other here, see [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Before you ask

- Try the demo first — it needs no external packages and no API keys:

  ```bash
  python3 -m support_platform.cli demo
  python3 -m support_platform.cli ask "ما مواعيد العمل؟"
  ```

- Check whether the knowledge base actually contains the answer. By design,
  the system answers only from retrieved passages with citations; when the
  knowledge base does not contain the answer, it says so and escalates to a
  human instead of inventing prices, policy, or facts. An escalation on a
  question your knowledge base cannot answer is expected behaviour, not a bug.
- Search existing issues first so duplicates can be linked instead of reopened.

## Where to go

- **Bug** (wrong citation, missed escalation, Arabic normalization retrieving
  the wrong passage, a crash): open an issue with the smallest reproduction
  you can make — the exact question, the knowledge-base passage involved, the
  command or API call, the citation returned, and the passage you expected —
  plus the full traceback if there is one, and your operating system and
  Python version. The Reporting a bug section of
  [CONTRIBUTING.md](CONTRIBUTING.md) lists the full recipe.
- **Feature idea**: open an issue describing the problem and user need first,
  then a short example — an input question and the cited answer or escalation
  you would expect — and how it fits the citation and escalation design rules.
- **Usage question** (ingesting a knowledge base, running the local server,
  reading the analytics or KB gap report): open an issue labelled as a
  question, and include the command you ran and what it printed. Remove any
  real customer data before posting.
- **Security problem**: do not open a public issue. Contact the maintainer
  privately through GitHub, with enough detail to reproduce it and without
  including real customer data, as described in the Security section of
  [CONTRIBUTING.md](CONTRIBUTING.md).

## What to expect

This is a maintained project, but support is best-effort: there is no response
time guarantee. A clear reproduction with the expected citation is the single
fastest way to get a useful answer. If you fix the problem yourself, a pull
request following the checklist in [CONTRIBUTING.md](CONTRIBUTING.md) is very
welcome.

## ملخص بالعربية

- جرّب العرض التجريبي أولًا؛ لا يحتاج إلى حزم خارجية ولا مفاتيح API.
- النظام يجيب فقط من مقاطع مُسترجعة مع الاستشهاد بها؛ فإن لم تحتوِ قاعدة
  المعرفة على الإجابة، صرّح بذلك وحوّل السؤال إلى إنسان بدل اختراع إجابة،
  وهذا سلوك مقصود وليس خطأ.
- للإبلاغ عن خطأ: افتح قضية بأصغر مثال قابل لإعادة الإنتاج — السؤال بالضبط،
  والمقطع المعني، والأمر المُستخدم، والاستشهاد الذي ظهر، والمقطع المتوقع.
- لمشكلة أمنية: لا تفتح قضية عامة، وتواصل مع المشرف بشكل خاص عبر GitHub
  دون تضمين بيانات عملاء حقيقية.
