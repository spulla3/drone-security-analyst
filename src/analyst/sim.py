from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Iterable, List

from .models import Frame, Telemetry


def _parse_ts(ts: str) -> datetime:
    return datetime.fromisoformat(ts)


def _fmt_ts(dt: datetime) -> str:
    return dt.isoformat(timespec="seconds")


def load_scenario(path: str | Path) -> Dict[str, Any]:
    p = Path(path)
    text = p.read_text()
    if p.suffix in {".yaml", ".yml"}:
        try:
            import yaml  # optional dependency
        except Exception as e:
            raise RuntimeError(
                "YAML scenario requires PyYAML. Install with `pip install pyyaml` or use .json"
            ) from e
        return yaml.safe_load(text)
    return json.loads(text)


def _default_telemetry(ts: str, zone: str, base: Dict[str, Any]) -> Telemetry:
    return Telemetry(
        ts=ts,
        lat=float(base.get("lat", 37.7749)),
        lon=float(base.get("lon", -122.4194)),
        alt_m=float(base.get("alt_m", 30.0)),
        heading_deg=float(base.get("heading_deg", 0.0)),
        zone=zone,
        battery_pct=float(base.get("battery_pct", 100.0)),
    )


def generate_frames(scenario: Dict[str, Any]) -> List[Frame]:
    frames: List[Frame] = []
    base_tel = scenario.get("telemetry_base", {})
    for i, item in enumerate(scenario.get("timeline", []), start=1):
        ts = item["ts"]
        zone = item.get("zone", "unknown")
        caption = item["caption"]
        objects = item.get("objects", [])
        tel = item.get("telemetry") or asdict(_default_telemetry(ts, zone, base_tel))
        tel["zone"] = zone
        frame = Frame(
            frame_id=f"F{i:04d}",
            ts=ts,
            zone=zone,
            caption=caption,
            objects=objects,
            telemetry=tel,
        )
        frames.append(frame)
    return frames


def write_jsonl(path: str | Path, rows: Iterable[Dict[str, Any]]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def simulate(scenario_path: str | Path, out_dir: str | Path) -> Dict[str, Any]:
    scenario = load_scenario(scenario_path)
    frames = generate_frames(scenario)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    write_jsonl(out / "frames.jsonl", [f.to_dict() for f in frames])
    write_jsonl(out / "telemetry.jsonl", [f.telemetry for f in frames if f.telemetry])
    meta = {
        "scenario": scenario.get("name", Path(scenario_path).stem),
        "source": str(scenario_path),
        "frame_count": len(frames),
        "start_ts": frames[0].ts if frames else None,
        "end_ts": frames[-1].ts if frames else None,
    }
    (out / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta
