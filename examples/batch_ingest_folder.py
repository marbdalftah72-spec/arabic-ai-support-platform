"""Batch ingestion example: ingest a whole folder of exported documents.

Useful when knowledge-base files arrive in a batch -- for example a folder
exported or downloaded from a drive -- instead of one file at a time.
Supported extensions match support_platform.kb.ingest_auto:
.json (FAQ), .csv (FAQ), .md/.markdown, and plain text for anything else
listed in SUPPORTED below. Unsupported files and unreadable files are
reported and skipped, never silently swallowed.

Run from the repository root:

    python3 examples/batch_ingest_folder.py path/to/folder
    python3 examples/batch_ingest_folder.py path/to/folder "سؤال للتجربة"

With no folder argument it ingests the bundled demo data folder (data/).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from support_platform import SupportEngine  # noqa: E402
from support_platform.kb import dedupe, ingest_auto  # noqa: E402

SUPPORTED = {".json", ".csv", ".md", ".markdown", ".txt"}


def ingest_folder(folder: Path):
    """Return (passages, per-file report lines) for every supported file."""
    passages, report = [], []
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        if path.suffix.lower() not in SUPPORTED:
            report.append(f"skip (unsupported): {path.name}")
            continue
        try:
            content = path.read_text(encoding="utf-8")
            found = ingest_auto(content, filename=path.name)
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            report.append(f"skip (unreadable): {path.name}: {exc}")
            continue
        passages.extend(found)
        report.append(f"ok: {path.name} -> {len(found)} passages")
    return dedupe(passages), report


def main(argv: list[str]) -> int:
    root = Path(__file__).resolve().parent.parent
    folder = Path(argv[1]) if len(argv) > 1 else root / "data"
    if not folder.is_dir():
        print(f"Not a folder: {folder}")
        return 2
    passages, report = ingest_folder(folder)
    for line in report:
        print(line)
    print(f"\nTotal: {len(passages)} unique passages from {folder}")
    if len(argv) > 2 and passages:
        engine = SupportEngine(passages)
        answer = engine.ask(argv[2], session_id="batch-example")
        print(f"\nQ: {argv[2]}")
        print(f"A [{answer.decision} {answer.confidence:.2f}]: {answer.text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
