# Drone Security Analyst Agent (Prototype)

FlytBase AI Engineer Assignment prototype: a simulated drone security analyst that ingests frame descriptions + telemetry, tracks entities over time, indexes evidence in SQLite, evaluates deterministic alert rules, and answers questions through a small evidence-grounded agent.

## What this prototype does

- **Simulates** docked-drone patrol frames and telemetry from JSON scenarios.
- **Tracks** objects across frames (simple identity heuristic) and builds events: arrive, depart, dwell, re-entry.
- **Indexes** frames, tracks, events, and alerts in SQLite for queryable evidence.
- **Alerts** with deterministic rules (loitering, after-hours intrusion, re-entry) and cooldown/dedupe.
- **Answers** operator questions from indexed evidence (`summary`, `alerts`, object/event queries).

## Quick start (macOS / Linux)

```bash
cd ~/Documents/drone-security-analyst
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

> If you don't have `python3`, install Python 3.10+ first (Homebrew: `brew install python`).

## Run scenarios

```bash
# Night loitering scenario
python -m analyst.cli run scenarios/night_loiter.json --out data/output/night_loiter

# Truck re-entry scenario
python -m analyst.cli run scenarios/truck_reentry.json --out data/output/truck_reentry
```

Each run writes: `frames.jsonl`, `telemetry.jsonl`, `tracks.json`, `events.json`, `alerts.json`, `summary.json`, `index.db`.

## Ask the agent

```bash
python -m analyst.cli ask data/output/night_loiter/index.db "Summarize what happened"
python -m analyst.cli ask data/output/night_loiter/index.db "Any alerts?"
python -m analyst.cli ask data/output/truck_reentry/index.db "Show truck events"
python -m analyst.cli ask data/output/truck_reentry/index.db "Did any vehicle enter twice?"
```

## Run tests

```bash
pytest -q
```

## Project structure

```text
src/analyst/
  sim.py        # scenario loader + frame/telemetry generation
  tracker.py    # track identity + event extraction
  index.py      # SQLite evidence index
  rules.py      # deterministic alert rules + cooldown
  agent.py      # evidence-grounded Q&A
  pipeline.py   # end-to-end run
  cli.py        # run / ask commands
scenarios/      # JSON scenario inputs
tests/          # pytest checks
docs/           # spec, architecture, report notes
```

## Design decisions

- **Deterministic core, LLM at edges:** rules decide alerts; an LLM (future) should only explain/summarize. This keeps alerts testable and auditable.
- **Evidence-linked alerts:** every alert carries rule, window, entity, confidence, and evidence frame/telemetry refs.
- **Simulated text frames:** assignment allows simulated frame descriptions; the same pipeline can accept real VLM frame outputs later.
- **SQLite first:** simple, local, inspectable. Can evolve to SQLite+FTS5+vector for hybrid search.

## AI tool usage log (fill in)

| Tool | Where used | What it produced | What I changed/verified |
|---|---|---|---|
|  |  |  |  |

## Next improvements

- Real VLM adapter (CLIP/BLIP/LLaVA) behind `PerceptionAdapter`.
- Hybrid retrieval (FTS5 + vector embeddings) and geo/time filters.
- LangChain tool-calling agent with strict evidence citations.
- Video summarization and follow-up Q&A.
- Scalability load test (10k+ frames) with p95 query latency.
