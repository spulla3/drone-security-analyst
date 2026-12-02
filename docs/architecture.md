# Architecture

## Pipeline

```mermaid
flowchart LR
  A[Scenario JSON/YAML\nframes + telemetry] --> B[Simulator]
  B --> C[frames.jsonl / telemetry.jsonl]
  C --> D[Tracker\nidentity + events]
  D --> E[SQLite Index\nframes/tracks/events/alerts]
  C --> F[Rule Engine\ndeterministic]
  D --> F
  F --> E
  E --> G[Agent / CLI Q&A\nevidence-grounded]
  F --> H[Alert Output\nseverity + evidence]
```

## Components

- **Simulator (`sim.py`)**: Loads scenario timeline; emits frame descriptions and telemetry. Time is simulated, never wall-clock.
- **Tracker (`tracker.py`)**: Assigns track IDs by class/label/zone heuristic; emits `arrive`, `depart`, `dwell`, `re_entry` events.
- **Index (`index.py`)**: SQLite schema for frames, tracks, events, alerts. Supports time/zone/object queries.
- **Rules (`rules.py`)**: Deterministic rules: `loitering` (person >= 120s), `after_hours_intrusion` (person 22:00–05:00), `re_entry` (same object/zone same day). 10-min cooldown per rule/entity/zone.
- **Agent (`agent.py`)**: Answers summary/alerts/object/event questions by querying indexed evidence. Returns "no evidence" when nothing matches.
- **CLI (`cli.py`)**: `run` pipeline, `ask` questions, and `frames` query (time/zone/object filters) over indexed evidence.

## Alert contract

```json
{
  "alert_id": "A0001",
  "rule": "loitering",
  "severity": "warning",
  "ts": "2026-01-01T00:05:00",
  "ts_window": ["2026-01-01T00:01:00", "2026-01-01T00:05:00"],
  "zone": "main_gate",
  "entity": {"track_id": "T0001", "label": "person in dark jacket", "class": "person"},
  "explanation": "...",
  "confidence": 0.9,
  "evidence_frame_ids": ["F0002"],
  "evidence_telemetry": [{"...": "..."}]
}
```

## Scalability path

- Batch inserts / WAL mode for SQLite at 10k+ frames.
- FTS5 for caption/object text; optional vector embeddings for semantic search.
- Replace text-frame adapter with VLM frame-captioning adapter behind same interface.
- Stream processing (queue) for live telemetry/video; rule engine stays deterministic.