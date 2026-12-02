from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

from .models import Alert


def _parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts)


def _seconds(a: str, b: str) -> float:
    return abs((_parse(b) - _parse(a)).total_seconds())


def evaluate(frames: List[Dict[str, Any]], tracks: List[Dict[str, Any]], events: List[Dict[str, Any]]) -> List[Alert]:
    alerts: List[Alert] = []
    aid = 1
    last_alert_key_ts: Dict[str, str] = {}

    def emit(rule: str, severity: str, ts: str, window: List[str], zone: str, entity: Dict[str, Any], explanation: str, confidence: float, evidence: List[str], telemetry: List[Dict[str, Any]]):
        nonlocal aid
        key = f"{rule}|{entity.get('track_id') or entity.get('label') or 'na'}|{zone}"
        prev = last_alert_key_ts.get(key)
        if prev and _seconds(prev, ts) < 600:  # cooldown 10 min
            return
        alerts.append(Alert(
            alert_id=f"A{aid:04d}",
            rule=rule,
            severity=severity,
            ts=ts,
            ts_window=window,
            zone=zone,
            entity=entity,
            explanation=explanation,
            confidence=confidence,
            evidence_frame_ids=evidence,
            evidence_telemetry=telemetry,
        ))
        last_alert_key_ts[key] = ts
        aid += 1

    frame_by_id = {f["frame_id"]: f for f in frames}

    # Loitering: person track dwell >= 120s
    for t in tracks:
        if t.get("object_class") == "person":
            dur = _seconds(t["first_ts"], t["last_ts"])
            if dur >= 120:
                ev_frames = t.get("frame_ids", [])[:5]
                tel = [frame_by_id[f]["telemetry"] for f in ev_frames if f in frame_by_id and frame_by_id[f].get("telemetry")]
                emit(
                    rule="loitering",
                    severity="warning",
                    ts=t["last_ts"],
                    window=[t["first_ts"], t["last_ts"]],
                    zone=t["zone"],
                    entity={"track_id": t["track_id"], "label": t["label"], "class": t["object_class"]},
                    explanation=f"{t['label']} loitering near {t['zone']} for {int(dur)}s ({t['first_ts']}–{t['last_ts']}).",
                    confidence=0.9,
                    evidence=ev_frames,
                    telemetry=tel,
                )

    # Re-entry same day
    for e in events:
        if e.get("event_type") == "re_entry":
            emit(
                rule="re_entry",
                severity="info",
                ts=e["ts"],
                window=[e.get("details", {}).get("previous_ts", e["ts"]), e["ts"]],
                zone=e["zone"],
                entity={"track_id": e["track_id"], "label": e.get("details", {}).get("label", "object")},
                explanation=f"{e.get('details',{}).get('label','Object')} re-entered {e['zone']} at {e['ts']} (previous {e.get('details',{}).get('previous_ts')}).",
                confidence=0.95,
                evidence=[],
                telemetry=[],
            )

    # Intrusion: person after 22:00 local sim time
    for t in tracks:
        if t.get("object_class") == "person":
            hour = int(t["first_ts"][11:13])
            if hour >= 22 or hour < 5:
                ev_frames = t.get("frame_ids", [])[:3]
                tel = [frame_by_id[f]["telemetry"] for f in ev_frames if f in frame_by_id and frame_by_id[f].get("telemetry")]
                emit(
                    rule="after_hours_intrusion",
                    severity="critical",
                    ts=t["first_ts"],
                    window=[t["first_ts"], t["last_ts"]],
                    zone=t["zone"],
                    entity={"track_id": t["track_id"], "label": t["label"], "class": t["object_class"]},
                    explanation=f"Person detected near {t['zone']} during after-hours window at {t['first_ts']}.",
                    confidence=0.92,
                    evidence=ev_frames,
                    telemetry=tel,
                )

    return alerts
