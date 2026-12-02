from __future__ import annotations

import argparse
import json

from . import agent, dashboard, index, pipeline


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

    q_p = sub.add_parser("frames", help="Query indexed frames by time/object/zone")
    q_p.add_argument("db", help="Path to SQLite DB")
    q_p.add_argument("--object", dest="object_text", default=None, help="Object/text filter")
    q_p.add_argument("--zone", default=None, help="Zone filter")
    q_p.add_argument("--start", default=None, help="Start timestamp (ISO)")
    q_p.add_argument("--end", default=None, help="End timestamp (ISO)")
    q_p.add_argument("--limit", type=int, default=20, help="Max rows")

    d_p = sub.add_parser("dashboard", help="Generate local HTML dashboard from scenario outputs")
    d_p.add_argument("runs", nargs="+", help="Run output directories (contain summary.json/alerts.json/...) ")
    d_p.add_argument("--out", default="data/output/dashboard.html", help="Output HTML file")

    args = parser.parse_args()
    if args.cmd == "run":
        summary = pipeline.run_scenario(args.scenario, args.out, args.db)
        print(json.dumps(summary, indent=2))
    elif args.cmd == "ask":
        result = agent.answer(args.question, args.db)
        print(json.dumps(result, indent=2))
    elif args.cmd == "frames":
        conn = index.connect(args.db)
        try:
            rows = index.query_frames(
                conn,
                zone=args.zone,
                object_text=args.object_text,
                start_ts=args.start,
                end_ts=args.end,
                limit=args.limit,
            )
        finally:
            conn.close()
        print(json.dumps({"count": len(rows), "frames": rows}, indent=2))
    elif args.cmd == "dashboard":
        out = dashboard.write_dashboard(args.out, args.runs)
        print(json.dumps({"dashboard": str(out), "runs": args.runs}, indent=2))


if __name__ == "__main__":
    main()
