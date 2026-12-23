"""Ingestion example: Markdown headings become passage titles.

Run from the repository root:

    python3 examples/ingest_markdown.py

The Markdown below is illustrative example data written for this file.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from support_platform import SupportEngine  # noqa: E402
from support_platform.kb import dedupe, ingest_markdown  # noqa: E402

MARKDOWN = """# الشحن
يصل الطلب خلال يومين إلى ثلاثة أيام عمل داخل المدينة.

# الإرجاع
يمكن إرجاع المنتج خلال أربعة عشر يومًا بشرط سلامة العبوة.
"""


def main() -> int:
    passages = dedupe(ingest_markdown(MARKDOWN, source="example.md"))
    print(f"Ingested {len(passages)} passages:")
    for passage in passages:
        print(f"- {passage.title}: {passage.text}")

    engine = SupportEngine(passages)
    answer = engine.ask("الشحن بياخد قد ايه؟", session_id="ingest-example")
    print(f"\nQ: الشحن بياخد قد ايه؟")
    print(f"A [{answer.decision} {answer.confidence:.2f}]: {answer.text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
