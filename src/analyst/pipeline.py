from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from . import index, rules, sim, tracker


def run_scenario(scenario_path: str | Path, out_dir: str | Path, db_path: str | Path | None = None) -> Dict[str, Any]:
    scenario_path = Path(scenario_path)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    db_path = Path(db_path) if db_path else out_dir / "index.db"

    meta = sim.simulate(scenario_path, out_dir)
    frames = [json.loads(line) for line in (out_dir / "frames.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]

    tracks = [t.to_dict() for t in tracker.build_tracks(frames)]
    events = [e.to_dict() for e in tracker.build_events(frames, [tracker.Track(**{k: v for k, v in t.items()}) for t in tracks])]

    # evaluate rules expects dict-like track/event objects
    alerts = [a.to_dict() for a in rules.evaluate(frames, tracks, events)]

    conn = index.connect(db_path)
    try:
        index.index_frames(conn, frames)
        index.upsert_tracks(conn, tracks)
        index.upsert_events(conn, events)
        index.upsert_alerts(conn, alerts)
    finally:
        conn.close()

    (out_dir / "tracks.json").write_text(json.dumps(tracks, indent=2), encoding="utf-8")
    (out_dir / "events.json").write_text(json.dumps(events, indent=2), encoding="utf-8")
    (out_dir / "alerts.json").write_text(json.dumps(alerts, indent=2), encoding="utf-8")

    summary = {
        **meta,
        "db": str(db_path),
        "tracks": len(tracks),
        "events": len(events),
        "alerts": len(alerts),
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
