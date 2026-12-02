from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import agent, pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Drone Security Analyst Agent prototype")
    sub = parser.add_subparsers(dest="cmd", required=True)

    run_p = sub.add_parser("run", help="Run a scenario through simulate->track->index->rules")
    run_p.add_argument("scenario", help="Path to scenario YAML/JSON")
    run_p.add_argument("--out", default="data/output/run", help="Output directory")
    run_p.add_argument("--db", default=None, help="Optional SQLite DB path")

    ask_p = sub.add_parser("ask", help="Ask a question against an indexed DB")
    ask_p.add_argument("db", help="Path to SQLite DB")
    ask_p.add_argument("question", help="Question to ask")

    args = parser.parse_args()
    if args.cmd == "run":
        summary = pipeline.run_scenario(args.scenario, args.out, args.db)
        print(json.dumps(summary, indent=2))
    elif args.cmd == "ask":
        result = agent.answer(args.question, args.db)
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
