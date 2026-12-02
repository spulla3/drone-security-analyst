from __future__ import annotations

from dataclasses import asdict
from datetime import datetime
from typing import Any, Dict, List

from .models import Event, Track


def _parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts)


def _sig(obj: Dict[str, Any], zone: str) -> str:
    cls = obj.get("class", "unknown")
    color = obj.get("color", "").lower()
    model = obj.get("model", "").lower()
    label = obj.get("label", "").lower()
    ident = model or label or color
    return f"{cls}|{ident}|{zone}".strip("|")


def build_tracks(frames: List[Dict[str, Any]]) -> List[Track]:
    active: Dict[str, Track] = {}
    finished: List[Track] = []
    last_seen: Dict[str, datetime] = {}
    gap_seconds = 120

    for frame in frames:
        ts = frame["ts"]
        dt = _parse(ts)
        zone = frame.get("zone", "unknown")
        seen_sigs = set()

        # expire stale active tracks
        for sig, t in list(active.items()):
            if (dt - last_seen[sig]).total_seconds() > gap_seconds:
                finished.append(t)
                del active[sig]
                del last_seen[sig]

        for obj in frame.get("objects", []):
            sig = _sig(obj, zone)
            seen_sigs.add(sig)
            label = obj.get("label") or " ".join(x for x in [obj.get("color"), obj.get("model"), obj.get("class")] if x).strip()
            if sig not in active:
                track = Track(
                    track_id=f"T{len(finished)+len(active)+1:04d}",
                    object_class=obj.get("class", "unknown"),
                    label=label or obj.get("class", "unknown"),
                    zone=zone,
                    first_ts=ts,
                    last_ts=ts,
                    frame_ids=[frame["frame_id"]],
                    attributes={k: v for k, v in obj.items() if k in {"color", "model", "plate"}},
                )
                active[sig] = track
            else:
                track = active[sig]
                track.last_ts = ts
                if frame["frame_id"] not in track.frame_ids:
                    track.frame_ids.append(frame["frame_id"])
                for k in ("color", "model", "plate"):
                    if obj.get(k):
                        track.attributes[k] = obj[k]
            last_seen[sig] = dt

    finished.extend(active.values())
    return finished


def build_events(frames: List[Dict[str, Any]], tracks: List[Track]) -> List[Event]:
    events: List[Event] = []
    eid = 1
    by_label: Dict[str, List[Track]] = {}
    for t in tracks:
        key = f"{t.object_class}|{t.label.lower()}|{t.zone}"
        by_label.setdefault(key, []).append(t)
        events.append(Event(f"E{eid:04d}", "arrive", t.track_id, t.first_ts, t.zone, {"label": t.label}))
        eid += 1
        events.append(Event(f"E{eid:04d}", "depart", t.track_id, t.last_ts, t.zone, {"label": t.label}))
        eid += 1
        dur = (_parse(t.last_ts) - _parse(t.first_ts)).total_seconds()
        if dur >= 120:
            events.append(Event(f"E{eid:04d}", "dwell", t.track_id, t.last_ts, t.zone, {"label": t.label, "duration_s": int(dur)}))
            eid += 1

    for key, ts_ in by_label.items():
        ts_.sort(key=lambda x: x.first_ts)
        for prev, cur in zip(ts_, ts_[1:]):
            if prev.first_ts[:10] == cur.first_ts[:10]:
                events.append(Event(
                    f"E{eid:04d}", "re_entry", cur.track_id, cur.first_ts, cur.zone,
                    {"label": cur.label, "previous_track": prev.track_id, "previous_ts": prev.first_ts}
                ))
                eid += 1
    events.sort(key=lambda e: (e.ts, e.event_id))
    return events
