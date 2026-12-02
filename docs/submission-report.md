# Drone Security Analyst Agent — Submission Report

**Author:** Sidhu Vignesh  
**Assignment:** FlytBase AI Engineer Assignment  
**Project:** Drone Security Analyst Agent (Prototype)  
**Repo:** https://github.com/spulla3/drone-security-analyst (private)

---

## 1. Problem statement

Design and prototype a Drone Security Analyst Agent for a docked drone that monitors a fixed property. The system should process simulated drone telemetry and video frames, identify objects/events over time, generate real-time alerts, and support frame-by-frame indexing for querying. The prototype should also demonstrate AI-assisted development and clear documentation.

## 2. Approach and assumptions

### Approach
I built a deterministic, evidence-linked pipeline:

1. **Simulate** frame descriptions + telemetry from JSON scenarios.
2. **Track** entities across frames and emit events (`arrive`, `depart`, `dwell`, `re_entry`).
3. **Index** frames, tracks, events, alerts in SQLite for queryability.
4. **Evaluate rules** deterministically to generate alerts with evidence.
5. **Answer questions** through a CLI agent grounded in indexed evidence.
6. **Review visually** via a generated local HTML dashboard.

### Assumptions
- **Input**: simulated text frame descriptions and telemetry (assignment allows this). Each frame includes `ts`, `zone`, `caption`, `objects`, and telemetry.
- **Identity**: simple heuristic (class/label/zone, time gap) is sufficient for the prototype; real video would need a stronger tracker.
- **Rules**: deterministic rules are preferred for alerting; LLMs (future) are for explanation/summarization, not alert decisions.
- **Environment**: local macOS execution, Python 3.9+, no external services required.

## 3. Architecture

### Pipeline

```mermaid
flowchart LR
  A[Scenario JSON\nframes + telemetry] --> B[Simulator\nsim.py]
  B --> C[frames.jsonl / telemetry.jsonl]
  C --> D[Tracker\ntracker.py\nidentity + events]
  D --> E[SQLite Index\nindex.py\nframes/tracks/events/alerts]
  C --> F[Rule Engine\nrules.py\ndeterministic]
  D --> F
  F --> E
  E --> G[Agent / CLI Q&A\nagent.py\nevidence-grounded]
  F --> H[Alerts\nevidence-linked JSON]
  E --> I[Local Dashboard\ndashboard.py]
```

### Components

| Component | Responsibility | Key output |
|---|---|---|
| `sim.py` | Load scenario, emit frames/telemetry | `frames.jsonl`, `telemetry.jsonl` |
| `tracker.py` | Track entities, build events | `tracks.json`, `events.json` |
| `index.py` | Persist/query evidence in SQLite | `index.db`, query results |
| `rules.py` | Deterministic alerts + cooldown | `alerts.json` |
| `agent.py` | Evidence-grounded Q&A | answer + evidence |
| `dashboard.py` | Static local review UI | `dashboard.html` |
| `cli.py` | `run`, `frames`, `ask`, `dashboard` | operator interface |

### Alert contract (evidence-linked)

Every alert includes:
- `rule`, `severity`, `ts`, `ts_window`, `zone`
- `entity` (track/label/class)
- `explanation`, `confidence`
- `evidence_frame_ids`, `evidence_telemetry`

This makes alerts auditable: an operator can inspect the exact frames/telemetry behind each alert.

## 4. Results / examples

### Scenario A: Night loiter (`night_loiter.json`)

**Run summary (actual):**
```json
{
  "scenario": "night_loiter",
  "frame_count": 5,
  "start_ts": "2026-01-01T00:00:00",
  "end_ts": "2026-01-01T00:05:00",
  "tracks": 1,
  "events": 3,
  "alerts": 2
}
```

**Detected alerts (actual):**
- `loitering` (warning): person in dark jacket loitering near `main_gate` for 240s (00:01:00–00:05:00), confidence 0.9, evidence frames `F0002-F0005`.
- `after_hours_intrusion` (critical): person detected near `main_gate` during after-hours window at 00:01:00, confidence 0.92, evidence frames `F0002-F0004`.

**Why this matters:** it demonstrates temporal reasoning (dwell duration) and evidence attachment, not just single-frame captioning.

### Scenario B: Truck re-entry (`truck_reentry.json`)

**Run summary (actual):**
```json
{
  "scenario": "truck_reentry",
  "frame_count": 5,
  "start_ts": "2026-01-01T09:00:00",
  "end_ts": "2026-01-01T15:01:00",
  "tracks": 2,
  "events": 5,
  "alerts": 1
}
```

**Evidence query (actual):** `frames --object F150` returned 4 indexed frames (09:00, 09:01, 15:00, 15:01) in zone `garage`, showing the blue Ford F150 entering, parked, returning, and stationary — supporting re-entry detection.

**Agent Q&A:** `ask ... "Summarize what happened"` / `"Any alerts?"` / `"Show truck events"` return answers grounded in indexed rows; when no evidence matches, the agent responds accordingly.

## 5. Validation / QA

### Automated tests
Command:
```bash
PYTHONPATH=src pytest -q
```
Result: **2 passed**.

| Test | Checks | Result |
|---|---|---|
| `test_night_loiter_generates_alert` | night scenario produces loitering/after-hours alert | PASS |
| `test_truck_reentry_logged` | F150 frames indexed; `re_entry` event present | PASS |

### Manual verification
- Ran both scenarios end-to-end; inspected `summary.json` and `alerts.json`.
- Verified `frames` CLI query by object (`F150`) and by zone+time window (`main_gate`, 00:01–00:05).
- Verified agent responses for summary/alerts/object queries.
- Generated and opened local dashboard; confirmed alerts, evidence, tracks, and timeline render correctly.

### Known limitations
- Identity tracking is heuristic (suitable for simulated structured frames; real video needs stronger tracker).
- Rule set is small; no geofencing/polygon zones yet.
- Agent is simple evidence retrieval/summarization, not a full tool-calling LLM agent.
- No live video/VLM ingestion; no scalability benchmark included in this run.

## 6. AI tool usage

AI tools used: **OpenCode (Big Pickle model)** for scaffolding, code edits, and documentation drafting.

| Time | Tool | Task | Used | Verified/changed |
|---|---|---|---|---|
| 2026-12-02 | OpenCode/Big Pickle | Scaffold prototype | Initial structure, pipeline, tests, docs | Ran scenarios, fixed YAML/JSON loading, fixed truck query matching, verified pytest |
| 2026-12-02 | OpenCode/Big Pickle | Add frame query CLI | `frames` command | Ran F150 and zone+time queries; verified outputs |
| 2026-12-02 | OpenCode/Big Pickle | Add local dashboard | `dashboard.py` + CLI | Generated HTML, checked rendering, confirmed no raw JSON/pre blocks, pytest still passing |

Human review: all commands were executed locally, outputs inspected, and commits pushed manually/explicitly. AI suggestions were treated as drafts, not trusted blindly.

## 7. What I would improve with more time

1. **Real perception adapter**: plug in VLM/object detector (CLIP/BLIP/LLaVA/YOLO) behind a `PerceptionAdapter` interface; keep the same downstream pipeline.
2. **Hybrid indexing**: FTS5 for text + vector embeddings for semantic search + geo/time filters.
3. **Better tracking**: IoU/embedding tracker, track merge/split handling, confidence calibration.
4. **Agent upgrade**: LangChain tool-calling with strict citations, conversation memory, and "no evidence" guardrails.
5. **Scalability & ops**: 10k+ frame load test, p95 query latency, WAL/batch inserts, stream ingestion, alert acknowledgment UI.
6. **Security QA**: adversarial tests (prompt injection in captions, lookalike vehicles, telemetry gaps, duplicate events).
