from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


def load_run(out_dir: str | Path) -> Dict[str, Any]:
    out = Path(out_dir)

    def j(name: str, default: Any) -> Any:
        p = out / name
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default

    def jl(name: str) -> List[Dict[str, Any]]:
        p = out / name
        if not p.exists():
            return []
        rows = []
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                rows.append(json.loads(line))
        return rows

    return {
        "name": out.name,
        "summary": j("summary.json", {}),
        "alerts": j("alerts.json", []),
        "tracks": j("tracks.json", []),
        "events": j("events.json", []),
        "frames": jl("frames.jsonl"),
    }


def build_dashboard(runs: List[Dict[str, Any]]) -> str:
    data = json.dumps(runs, ensure_ascii=False).replace("</", "<\\/")
    template = """<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Drone Security Analyst Dashboard</title>
<style>
body{font-family:system-ui,-apple-system,sans-serif;margin:0;background:#0b1020;color:#e8ecf3}
header{padding:20px 24px;border-bottom:1px solid #26304a;background:#121a30}
h1{margin:0;font-size:22px} .sub{color:#9fb0d0;margin-top:4px}
.wrap{padding:20px;max-width:1400px;margin:0 auto}
.controls{display:flex;gap:12px;align-items:center;margin-bottom:16px;flex-wrap:wrap}
select{background:#18233d;color:#e8ecf3;border:1px solid #33466f;border-radius:8px;padding:8px 10px}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-bottom:16px}
.card{background:#121a30;border:1px solid #26304a;border-radius:12px;padding:14px}
.k{color:#9fb0d0;font-size:12px} .v{font-size:24px;font-weight:700;margin-top:4px}
.panel{background:#121a30;border:1px solid #26304a;border-radius:12px;padding:14px;margin-bottom:16px}
h2{margin:0 0 10px;font-size:16px}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{padding:8px;border-bottom:1px solid #26304a;text-align:left;vertical-align:top}
th{color:#9fb0d0;font-weight:600}
.pill{display:inline-block;padding:2px 8px;border-radius:999px;font-size:12px;text-transform:uppercase}
.critical{background:#5c1820}.warning{background:#5a430f}.info{background:#183b5c}
pre{white-space:pre-wrap;word-break:break-word;margin:0;font-size:12px;color:#cfe0ff}
.muted{color:#9fb0d0}
.split{display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media (max-width:900px){.grid{grid-template-columns:repeat(2,1fr)} .split{grid-template-columns:1fr}}
</style></head><body>
<header><h1>Drone Security Analyst Dashboard</h1><div class="sub">Local prototype view generated from scenario evidence outputs</div></header>
<div class="wrap">
  <div class="controls"><label>Scenario <select id="scenario"></select></label><span id="meta" class="muted"></span></div>
  <div class="grid">
    <div class="card"><div class="k">Frames</div><div class="v" id="mFrames">-</div></div>
    <div class="card"><div class="k">Tracks</div><div class="v" id="mTracks">-</div></div>
    <div class="card"><div class="k">Events</div><div class="v" id="mEvents">-</div></div>
    <div class="card"><div class="k">Alerts</div><div class="v" id="mAlerts">-</div></div>
  </div>
  <div class="panel"><h2>Alerts (evidence-linked)</h2><table><thead><tr><th>ID</th><th>Severity</th><th>Rule</th><th>Time</th><th>Zone</th><th>Entity</th><th>Explanation</th><th>Evidence frames</th></tr></thead><tbody id="alerts"></tbody></table></div>
  <div class="split">
    <div class="panel"><h2>Frames</h2><table><thead><tr><th>Frame</th><th>Time</th><th>Zone</th><th>Caption</th><th>Objects</th></tr></thead><tbody id="frames"></tbody></table></div>
    <div class="panel"><h2>Tracks</h2><table><thead><tr><th>ID</th><th>Class</th><th>Label</th><th>Zone</th><th>Window</th></tr></thead><tbody id="tracks"></tbody></table>
    <h2 style="margin-top:14px">Events</h2><table><thead><tr><th>ID</th><th>Type</th><th>Track</th><th>Time</th><th>Details</th></tr></thead><tbody id="events"></tbody></table></div>
  </div>
</div>
<script>
const RUNS = __DATA__;
const sel = document.getElementById('scenario');
RUNS.forEach((r,i)=>{const o=document.createElement('option');o.value=i;o.textContent=r.name;sel.appendChild(o);});
function esc(s){return String(s==null?'':s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');}
function render(){
  const r = RUNS[+sel.value]; if(!r) return;
  const s = r.summary || {};
  document.getElementById('mFrames').textContent = s.frame_count ?? r.frames.length;
  document.getElementById('mTracks').textContent = s.tracks ?? r.tracks.length;
  document.getElementById('mEvents').textContent = s.events ?? r.events.length;
  document.getElementById('mAlerts').textContent = s.alerts ?? r.alerts.length;
  document.getElementById('meta').textContent = `${s.start_ts||''} -> ${s.end_ts||''} | ${s.source||''}`;
  document.getElementById('alerts').innerHTML = (r.alerts||[]).map(a=>`<tr><td>${esc(a.alert_id)}</td><td><span class="pill ${esc(a.severity)}">${esc(a.severity)}</span></td><td>${esc(a.rule)}</td><td>${esc(a.ts)}</td><td>${esc(a.zone)}</td><td><pre>${esc(JSON.stringify(a.entity,null,2))}</pre></td><td>${esc(a.explanation)}</td><td>${esc((a.evidence_frame_ids||[]).join(', '))}</td></tr>`).join('') || '<tr><td colspan="8" class="muted">No alerts</td></tr>';
  document.getElementById('frames').innerHTML = (r.frames||[]).map(f=>`<tr><td>${esc(f.frame_id)}</td><td>${esc(f.ts)}</td><td>${esc(f.zone)}</td><td>${esc(f.caption)}</td><td><pre>${esc(JSON.stringify(f.objects||[],null,2))}</pre></td></tr>`).join('') || '<tr><td colspan="5" class="muted">No frames</td></tr>';
  document.getElementById('tracks').innerHTML = (r.tracks||[]).map(t=>`<tr><td>${esc(t.track_id)}</td><td>${esc(t.object_class)}</td><td>${esc(t.label)}</td><td>${esc(t.zone)}</td><td>${esc(t.first_ts)} -> ${esc(t.last_ts)}</td></tr>`).join('') || '<tr><td colspan="5" class="muted">No tracks</td></tr>';
  document.getElementById('events').innerHTML = (r.events||[]).map(e=>`<tr><td>${esc(e.event_id)}</td><td>${esc(e.event_type)}</td><td>${esc(e.track_id)}</td><td>${esc(e.ts)}</td><td><pre>${esc(JSON.stringify(e.details||{},null,2))}</pre></td></tr>`).join('') || '<tr><td colspan="5" class="muted">No events</td></tr>';
}
sel.addEventListener('change', render); render();
</script></body></html>"""
    return template.replace("__DATA__", data)


def write_dashboard(out_html: str | Path, run_dirs: List[str | Path]) -> Path:
    runs = [load_run(d) for d in run_dirs]
    out = Path(out_html)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build_dashboard(runs), encoding="utf-8")
    return out
