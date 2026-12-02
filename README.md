# Drone Security Analyst Agent (Prototype)

**FlytBase AI Engineer Assignment — Sidhu Vignesh**

A local prototype of a **Drone Security Analyst Agent** for a docked drone monitoring a fixed property. It ingests simulated telemetry + frame descriptions, tracks entities over time, indexes evidence in SQLite, evaluates deterministic security rules, and exposes evidence-grounded Q&A plus a local HTML dashboard.

> Scope note: this is a prototype built around simulated text frames/telemetry (as allowed by the assignment). The perception layer is designed to be swappable for a real VLM later.

---

## 1) Features

- **Simulation**: JSON scenarios generate frame descriptions and telemetry (`sim.py`).
- **Tracking + events**: simple identity heuristic builds tracks and events: `arrive`, `depart`, `dwell`, `re_entry` (`tracker.py`).
- **Evidence index**: SQLite stores frames, tracks, events, alerts; queryable by time/zone/object (`index.py`).
- **Deterministic alerts**: rule engine with cooldown/dedupe; every alert includes evidence frame IDs and telemetry (`rules.py`).
- **Agent Q&A**: CLI answers summary/alerts/object/event questions grounded in indexed evidence (`agent.py`).
- **Local dashboard**: static HTML dashboard for reviewing alerts, frames, tracks, and events (`dashboard.py`).

## 2) Project structure

```text
drone-security-analyst/
├── src/analyst/
│   ├── cli.py        # CLI: run, ask, frames, dashboard
│   ├── sim.py        # scenario loader + frame/telemetry generation
│   ├── tracker.py    # track identity + event extraction
│   ├── index.py      # SQLite evidence index + queries
│   ├── rules.py      # deterministic alert rules + cooldown
│   ├── agent.py      # evidence-grounded Q&A
│   ├── pipeline.py   # end-to-end run orchestration
│   ├── dashboard.py  # local HTML dashboard generator
│   └── models.py     # dataclasses (Frame, Track, Event, Alert)
├── scenarios/        # JSON scenario inputs
├── tests/            # pytest checks
├── docs/
│   ├── spec.md
│   ├── architecture.md
│   ├── report-outline.md
│   └── ai-usage-log.md
├── data/output/      # generated run artifacts (gitignored)
├── pyproject.toml
└── README.md
```

## 3) Setup

### Prerequisites
- macOS/Linux
- Python 3.9+ (`python3 --version`)
- Git

### Install

```bash
cd ~/Documents/drone-security-analyst
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

> If you prefer not to use a venv, you can run with `PYTHONPATH=src python3 ...` from repo root.

## 4) Run the prototype

### A. Run scenarios (end-to-end)

```bash
PYTHONPATH=src python3 -m analyst.cli run scenarios/night_loiter.json --out data/output/night_loiter
PYTHONPATH=src python3 -m analyst.cli run scenarios/truck_reentry.json --out data/output/truck_reentry
```

Each run writes: `frames.jsonl`, `telemetry.jsonl`, `tracks.json`, `events.json`, `alerts.json`, `summary.json`, `index.db`.

### B. Query indexed evidence (frame-by-frame indexing)

```bash
# by object/text
PYTHONPATH=src python3 -m analyst.cli frames data/output/truck_reentry/index.db --object F150

# by zone + time window
PYTHONPATH=src python3 -m analyst.cli frames data/output/night_loiter/index.db --zone main_gate --start 2026-01-01T00:01:00 --end 2026-01-01T00:05:00
```

### C. Ask the agent (evidence-grounded)

```bash
PYTHONPATH=src python3 -m analyst.cli ask data/output/night_loiter/index.db "Summarize what happened"
PYTHONPATH=src python3 -m analyst.cli ask data/output/night_loiter/index.db "Any alerts?"
PYTHONPATH=src python3 -m analyst.cli ask data/output/truck_reentry/index.db "Show truck events"
```

### D. Generate and open the local dashboard

```bash
PYTHONPATH=src python3 -m analyst.cli dashboard data/output/night_loiter data/output/truck_reentry --out data/output/dashboard.html
open data/output/dashboard.html   # macOS
```

The dashboard is a static local HTML file (no internet server required). Use the scenario dropdown to switch runs and review alerts, evidence frames, tracks, and event timeline.

## 5) Tests

```bash
PYTHONPATH=src pytest -q
# or, if pytest installed in user site:
# PYTHONPATH=src /Users/sidhuvignesh/Library/Python/3.9/bin/pytest -q
```

Current checks validate:
- night loiter scenario produces loitering/after-hours alert
- truck scenario logs indexed F150 frames and a `re_entry` event

## 6) Design decisions

- **Deterministic core, LLM at edges**: rules decide alerts; LLM (future) should explain/summarize only. Keeps behavior testable and auditable.
- **Evidence-linked alerts**: every alert includes rule, severity, time window, zone, entity, confidence, explanation, and evidence frame/telemetry refs.
- **Simulated frames, real pipeline shape**: text frames are allowed by the brief; the same flow can accept real VLM frame outputs later.
- **SQLite first**: simple, local, inspectable. Easy to extend to FTS5/vector hybrid search.
- **Cooldown/dedupe**: prevents alert spam for repeated observations of the same entity/rule.

## 7) Alert contract (example)

```json
{
  "alert_id": "A0001",
  "rule": "loitering",
  "severity": "warning",
  "ts": "2026-01-01T00:05:00",
  "ts_window": ["2026-01-01T00:01:00", "2026-01-01T00:05:00"],
  "zone": "main_gate",
  "entity": {"track_id": "T0001", "label": "person in dark jacket", "class": "person"},
  "explanation": "person in dark jacket loitering near main_gate for 240s...",
  "confidence": 0.9,
  "evidence_frame_ids": ["F0002", "F0003", "F0004", "F0005"],
  "evidence_telemetry": [{"ts": "...", "lat": 37.7749, "lon": -122.4194, "alt_m": 30.0, "heading_deg": 90.0, "zone": "main_gate", "battery_pct": 88.0}]
}
```

## 8) AI tool usage

See `docs/ai-usage-log.md` for a timestamped log of AI-assisted steps, what was used, and what was manually verified/changed.

## 9) Limitations & next improvements

- **Perception**: simulated text frames only; add VLM adapter (CLIP/BLIP/LLaVA) behind a common interface.
- **Tracking**: heuristic identity; upgrade to IoU/embedding-based tracker for real video.
- **Retrieval**: basic SQL LIKE filters; add FTS5 + vector embeddings + geo/time filters.
- **Agent**: rule-based evidence Q&A; add LangChain tool-calling agent with strict citations and follow-up chat.
- **Scalability**: benchmark 10k+ frames, WAL mode, batching, p95 query latency; add stream ingestion.
- **UI**: add live map/telemetry replay, clip generation, alert acknowledgment workflow.

## 10) Submission checklist

- [ ] Private GitHub repo with code + README
- [ ] `assignments@flytbase.com` added as collaborator
- [ ] `docs/spec.md`, `docs/architecture.md`, report PDF
- [ ] `docs/ai-usage-log.md` filled
- [ ] Demo video(s) with voiceover
- [ ] No secrets committed (`.env` ignored)
