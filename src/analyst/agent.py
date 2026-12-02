from __future__ import annotations

import json
from typing import Any, Dict, List

from . import index


def _summarize_alerts(alerts: List[Dict[str, Any]]) -> str:
    if not alerts:
        return "No alerts were triggered in the indexed period."
    parts = []
    for a in alerts[:10]:
        parts.append(f"[{a['severity']}] {a['rule']} at {a['ts']} in {a['zone']}: {a['explanation']}")
    return "\n".join(parts)


def answer(question: str, db_path: str) -> Dict[str, Any]:
    q = question.lower()
    conn = index.connect(db_path)
    try:
        frames = index.query_frames(conn, limit=200)
        alerts = index.all_rows(conn, "alerts")
        tracks = index.all_rows(conn, "tracks")
        events = index.all_rows(conn, "events")

        if "summary" in q or "summarize" in q:
            zones = sorted({f["zone"] for f in frames})
            obj_counts: Dict[str, int] = {}
            for t in tracks:
                obj_counts[t["object_class"]] = obj_counts.get(t["object_class"], 0) + 1
            return {
                "answer": (
                    f"Observed {len(frames)} frames across zones {', '.join(zones) or 'none'}. "
                    f"Tracks: {obj_counts or 'none'}. Alerts: {len(alerts)}. "
                    + ("Top alert: " + alerts[0]["explanation"] if alerts else "No security alerts.")
                ),
                "evidence": {"alerts": alerts[:5], "tracks": tracks[:5]},
            }

        if "alert" in q or "loiter" in q or "intrusion" in q:
            relevant = [a for a in alerts if any(k in q for k in [a["rule"], a["severity"], a["zone"].lower(), "alert"])] or alerts
            return {"answer": _summarize_alerts(relevant), "evidence": {"alerts": relevant[:10]}}

        if "truck" in q or "vehicle" in q or "person" in q or "object" in q or "f150" in q:
            terms = []
            for t in ["f150", "truck", "vehicle", "person"]:
                if t in q:
                    terms.append(t)
            if "truck" in q and "vehicle" not in terms:
                terms.append("vehicle")
            hits = []
            seen = set()
            for term in terms or [""]:
                for h in index.query_frames(conn, object_text=term, limit=50):
                    if h["frame_id"] not in seen:
                        seen.add(h["frame_id"])
                        hits.append(h)
            if not hits:
                return {"answer": "No evidence in the index for that object query.", "evidence": {"frames": []}}
            lines = [f"{h['ts']} {h['zone']}: {h['caption']}" for h in hits[:10]]
            return {"answer": "Matching indexed frames:\n" + "\n".join(lines), "evidence": {"frames": hits[:10]}}

        if "event" in q or "entered" in q or "re-entry" in q or "reentry" in q:
            rel = [e for e in events if e["event_type"] in ("re_entry", "arrive", "depart")]
            if not rel:
                return {"answer": "No relevant events found in the index.", "evidence": {"events": []}}
            lines = [f"{e['ts']} {e['event_type']} track={e['track_id']} zone={e['zone']} {e['details_json']}" for e in rel[:15]]
            return {"answer": "Events:\n" + "\n".join(lines), "evidence": {"events": rel[:15]}}

        return {
            "answer": "I can answer from indexed evidence: ask for a summary, alerts, truck/person/object sightings, or events/re-entries.",
            "evidence": {"counts": {"frames": len(frames), "tracks": len(tracks), "events": len(events), "alerts": len(alerts)}},
        }
    finally:
        conn.close()
