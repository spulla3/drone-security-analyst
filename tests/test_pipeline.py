from pathlib import Path

from analyst import index, pipeline


def test_night_loiter_generates_alert(tmp_path: Path):
    out = tmp_path / "night"
    summary = pipeline.run_scenario("scenarios/night_loiter.json", out)
    assert summary["alerts"] >= 1
    conn = index.connect(out / "index.db")
    try:
        alerts = index.all_rows(conn, "alerts")
    finally:
        conn.close()
    rules = {a["rule"] for a in alerts}
    assert "loitering" in rules or "after_hours_intrusion" in rules


def test_truck_reentry_logged(tmp_path: Path):
    out = tmp_path / "truck"
    summary = pipeline.run_scenario("scenarios/truck_reentry.json", out)
    assert summary["tracks"] >= 1
    conn = index.connect(out / "index.db")
    try:
        frames = index.query_frames(conn, object_text="F150")
        events = index.all_rows(conn, "events")
    finally:
        conn.close()
    assert len(frames) >= 2
    assert any(e["event_type"] == "re_entry" for e in events)
