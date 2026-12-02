from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional


@dataclass
class Telemetry:
    ts: str  # ISO-like sim time: "2026-01-01T00:01:00"
    lat: float
    lon: float
    alt_m: float
    heading_deg: float
    zone: str
    battery_pct: float = 100.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Frame:
    frame_id: str
    ts: str
    zone: str
    caption: str
    objects: List[Dict[str, Any]] = field(default_factory=list)
    telemetry: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Track:
    track_id: str
    object_class: str
    label: str
    zone: str
    first_ts: str
    last_ts: str
    frame_ids: List[str] = field(default_factory=list)
    attributes: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Event:
    event_id: str
    event_type: str  # arrive, dwell, depart, re_entry
    track_id: str
    ts: str
    zone: str
    details: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Alert:
    alert_id: str
    rule: str
    severity: str  # info, warning, critical
    ts: str
    ts_window: List[str]
    zone: str
    entity: Dict[str, Any]
    explanation: str
    confidence: float
    evidence_frame_ids: List[str] = field(default_factory=list)
    evidence_telemetry: List[Dict[str, Any]] = field(default_factory=list)
    status: str = "open"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
