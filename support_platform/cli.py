"""Command line: demo seed, ingest files, ask questions, stats, serve."""
import argparse
import json
from pathlib import Path

from .analytics import dashboard
from .engine import SupportEngine
from .kb import dedupe, ingest_auto, ingest_faq_json
from .server import serve
from .store import Store

ROOT = Path(__file__).resolve().parent.parent


def build(db_path: str, seed_demo: bool = True):
    store = Store(db_path)
    if seed_demo and not store.load_passages():
        demo = (ROOT / "data" / "demo_kb.json").read_text(encoding="utf-8")
        store.save_passages(dedupe(ingest_faq_json(demo, "demo_kb.json")))
    engine = SupportEngine(store.load_passages(), store)
    return engine, store


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="support-platform")
    parser.add_argument("--db", default=str(ROOT / "support.db"))
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo")
    ask = sub.add_parser("ask")
    ask.add_argument("question")
    ask.add_argument("--session", default="cli")
    ingest = sub.add_parser("ingest")
    ingest.add_argument("files", nargs="+")
    sub.add_parser("stats")
    run = sub.add_parser("serve")
    run.add_argument("--host", default="127.0.0.1")
    run.add_argument("--port", type=int, default=8765)
    args = parser.parse_args(argv)

    engine, store = build(args.db)
    if args.command == "demo":
        print(f"Demo KB ready: {len(engine.passages)} passages (demo data).")
        for q in ("ما مواعيد العمل؟", "ازاي احجز موعد؟",
                  "عايز أكلم موظف", "What payment methods do you accept?"):
            a = engine.ask(q, session_id="demo-cli")
            print(f"\nQ: {q}\nA [{a.decision} {a.confidence:.2f}]: {a.text}")
    elif args.command == "ask":
        a = engine.ask(args.question, session_id=args.session)
        print(json.dumps({"text": a.text, "confidence": a.confidence,
                          "decision": a.decision, "reasons": a.reasons,
                          "citations": [vars(c) for c in a.citations]},
                         ensure_ascii=False, indent=2))
    elif args.command == "ingest":
        total = 0
        for name in args.files:
            path = Path(name)
            passages = dedupe(ingest_auto(path.read_text(encoding="utf-8"),
                                          path.name))
            total += store.save_passages(passages)
            print(f"{path.name}: {len(passages)} passages parsed")
        engine.rebuild(store.load_passages())
        print(f"Added {total}; KB now {len(engine.passages)} passages.")
    elif args.command == "stats":
        print(json.dumps(dashboard(store), ensure_ascii=False, indent=2))
    elif args.command == "serve":
        server = serve(engine, store, args.host, args.port)
        print(f"Admin:  http://{args.host}:{args.port}/")
        print(f"Widget: http://{args.host}:{args.port}/widget")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
