from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


SCHEMA = """
CREATE TABLE IF NOT EXISTS frames (
    frame_id TEXT PRIMARY KEY,
    ts TEXT NOT NULL,
    zone TEXT NOT NULL,
    caption TEXT NOT NULL,
    objects_json TEXT NOT NULL,
    telemetry_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tracks (
    track_id TEXT PRIMARY KEY,
    object_class TEXT NOT NULL,
    label TEXT NOT NULL,
    zone TEXT NOT NULL,
    first_ts TEXT NOT NULL,
    last_ts TEXT NOT NULL,
    frame_ids_json TEXT NOT NULL,
    attributes_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
    event_id TEXT PRIMARY KEY,
    event_type TEXT NOT NULL,
    track_id TEXT NOT NULL,
    ts TEXT NOT NULL,
    zone TEXT NOT NULL,
    details_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS alerts (
    alert_id TEXT PRIMARY KEY,
    rule TEXT NOT NULL,
    severity TEXT NOT NULL,
    ts TEXT NOT NULL,
    ts_window_json TEXT NOT NULL,
    zone TEXT NOT NULL,
    entity_json TEXT NOT NULL,
    explanation TEXT NOT NULL,
    confidence REAL NOT NULL,
    evidence_frame_ids_json TEXT NOT NULL,
    evidence_telemetry_json TEXT NOT NULL,
    status TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_frames_ts ON frames(ts);
CREATE INDEX IF NOT EXISTS idx_frames_zone ON frames(zone);
CREATE INDEX IF NOT EXISTS idx_events_ts ON events(ts);
CREATE INDEX IF NOT EXISTS idx_alerts_ts ON alerts(ts);
"""


def connect(db_path: str | Path) -> sqlite3.Connection:
    p = Path(db_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(p))
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def _j(v: Any) -> str:
    return json.dumps(v, ensure_ascii=False)


def index_frames(conn: sqlite3.Connection, frames: Iterable[Dict[str, Any]]) -> int:
    rows = [
        (
            f["frame_id"],
            f["ts"],
            f.get("zone", "unknown"),
            f.get("caption", ""),
            _j(f.get("objects", [])),
            _j(f.get("telemetry", {})),
        )
        for f in frames
    ]
    conn.executemany(
        "INSERT OR REPLACE INTO frames(frame_id,ts,zone,caption,objects_json,telemetry_json) VALUES (?,?,?,?,?,?)",
        rows,
    )
    conn.commit()
    return len(rows)


def upsert_tracks(conn: sqlite3.Connection, tracks: Iterable[Dict[str, Any]]) -> None:
    rows = [
        (
            t["track_id"],
            t["object_class"],
            t["label"],
            t["zone"],
            t["first_ts"],
            t["last_ts"],
            _j(t.get("frame_ids", [])),
            _j(t.get("attributes", {})),
        )
        for t in tracks
    ]
    conn.executemany(
        "INSERT OR REPLACE INTO tracks(track_id,object_class,label,zone,first_ts,last_ts,frame_ids_json,attributes_json) VALUES (?,?,?,?,?,?,?,?)",
        rows,
    )
    conn.commit()


def upsert_events(conn: sqlite3.Connection, events: Iterable[Dict[str, Any]]) -> None:
    rows = [
        (e["event_id"], e["event_type"], e["track_id"], e["ts"], e["zone"], _j(e.get("details", {})))
        for e in events
    ]
    conn.executemany(
        "INSERT OR REPLACE INTO events(event_id,event_type,track_id,ts,zone,details_json) VALUES (?,?,?,?,?,?)",
        rows,
    )
    conn.commit()


def upsert_alerts(conn: sqlite3.Connection, alerts: Iterable[Dict[str, Any]]) -> None:
    rows = [
        (
            a["alert_id"],
            a["rule"],
            a["severity"],
            a["ts"],
            _j(a.get("ts_window", [])),
            a["zone"],
            _j(a.get("entity", {})),
            a["explanation"],
            float(a.get("confidence", 0.0)),
            _j(a.get("evidence_frame_ids", [])),
            _j(a.get("evidence_telemetry", [])),
            a.get("status", "open"),
        )
        for a in alerts
    ]
    conn.executemany(
        """INSERT OR REPLACE INTO alerts(
            alert_id,rule,severity,ts,ts_window_json,zone,entity_json,explanation,confidence,
            evidence_frame_ids_json,evidence_telemetry_json,status
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        rows,
    )
    conn.commit()


def query_frames(conn: sqlite3.Connection, *, zone: Optional[str] = None, object_text: Optional[str] = None,
                 start_ts: Optional[str] = None, end_ts: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
    sql = "SELECT * FROM frames WHERE 1=1"
    params: List[Any] = []
    if zone:
        sql += " AND zone = ?"
        params.append(zone)
    if object_text:
        sql += " AND (caption LIKE ? OR objects_json LIKE ?)"
        like = f"%{object_text}%"
        params.extend([like, like])
    if start_ts:
        sql += " AND ts >= ?"
        params.append(start_ts)
    if end_ts:
        sql += " AND ts <= ?"
        params.append(end_ts)
    sql += " ORDER BY ts LIMIT ?"
    params.append(limit)
    cur = conn.execute(sql, params)
    return [dict(r) for r in cur.fetchall()]


def all_rows(conn: sqlite3.Connection, table: str) -> List[Dict[str, Any]]:
    cur = conn.execute(f"SELECT * FROM {table} ORDER BY 1")
    return [dict(r) for r in cur.fetchall()]
