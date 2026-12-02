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
<html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Drone Security Analyst · Patrol Review</title>
<style>
:root{
  --bg:#f5f6fa; --card:#ffffff; --ink:#111827; --muted:#6b7280; --line:#e6e8ef;
  --chip:#f3f4f6; --chip-ink:#374151; --row:#f7f8fb;
  --brand:#4f46e5; --brand-soft:#eef2ff;
  --critical:#dc2626; --critical-soft:#fef2f2;
  --warning:#d97706; --warning-soft:#fffbeb;
  --info:#2563eb; --info-soft:#eff6ff;
  --ok:#059669; --ok-soft:#ecfdf5;
  --shadow:0 1px 2px rgba(16,24,40,.04),0 1px 3px rgba(16,24,40,.03);
  --header:linear-gradient(120deg,#312e81 0%,#4f46e5 55%,#6366f1 100%);
}
:root[data-theme="dark"]{
  --bg:#0b1020; --card:#131b30; --ink:#e8ecf7; --muted:#93a1bd; --line:#24304c;
  --chip:#1c2740; --chip-ink:#cbd6ea; --row:#18213a;
  --brand:#818cf8; --brand-soft:#252b58;
  --critical:#f87171; --critical-soft:#3c1a22;
  --warning:#fbbf24; --warning-soft:#3a2c14;
  --info:#60a5fa; --info-soft:#172c4d;
  --ok:#34d399; --ok-soft:#12332c;
  --shadow:0 1px 2px rgba(0,0,0,.25),0 8px 24px rgba(0,0,0,.12);
  --header:linear-gradient(120deg,#0b1020 0%,#1e2a5a 55%,#312e81 100%);
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,Helvetica,Arial,sans-serif;
  font-size:14px;line-height:1.5;-webkit-font-smoothing:antialiased;transition:background .2s,color .2s}
header{background:var(--header);color:#fff;padding:28px 0;border-bottom:1px solid rgba(255,255,255,.06)}
.head-in{max-width:1200px;margin:0 auto;padding:0 24px;display:flex;justify-content:space-between;
  align-items:flex-end;gap:24px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:14px}
.logo{width:42px;height:42px;border-radius:12px;background:rgba(255,255,255,.14);
  display:grid;place-items:center;font-size:20px;border:1px solid rgba(255,255,255,.12)}
h1{margin:0;font-size:22px;letter-spacing:-.02em;font-weight:700;color:#fff}
.tag{opacity:.78;font-size:13px;margin-top:2px;color:#dfe6ff}
.ctrls{display:flex;gap:10px;align-items:flex-end;flex-wrap:wrap}
.selector{display:flex;flex-direction:column;gap:6px}
.selector label{font-size:11px;text-transform:uppercase;letter-spacing:.08em;opacity:.75;color:#e6ebff}
select{appearance:none;background:rgba(255,255,255,.14);color:#fff;border:1px solid rgba(255,255,255,.28);
  border-radius:10px;padding:9px 36px 9px 12px;font-size:14px;font-weight:600;cursor:pointer;min-width:180px;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='14' height='14' viewBox='0 0 24 24' fill='none' stroke='white' stroke-width='2.5'><path d='M6 9l6 6 6-6'/></svg>");
  background-repeat:no-repeat;background-position:right 12px center}
select option{color:#111827;background:#fff}
.tbtn{background:rgba(255,255,255,.13);color:#fff;border:1px solid rgba(255,255,255,.28);
  border-radius:10px;padding:9px 13px;font-size:13px;font-weight:600;cursor:pointer;white-space:nowrap}
.tbtn:hover{background:rgba(255,255,255,.24)}
.wrap{max-width:1200px;margin:0 auto;padding:24px}
.rangeline{display:flex;gap:8px;align-items:center;color:var(--muted);font-size:13px;margin:-4px 0 18px;flex-wrap:wrap}
.dot{width:5px;height:5px;border-radius:50%;background:var(--muted);opacity:.5}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-bottom:20px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;
  box-shadow:var(--shadow);transition:background .2s,border-color .2s}
.k{color:var(--muted);font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.06em}
.v{font-size:30px;font-weight:750;letter-spacing:-.03em;margin-top:8px;font-variant-numeric:tabular-nums}
.card.warn .v{color:var(--warning)} .card.hot .v{color:var(--critical)}
h2{font-size:15px;font-weight:700;margin:0 0 14px;display:flex;align-items:center;gap:8px}
h2 .count{background:var(--brand-soft);color:var(--brand);font-size:12px;font-weight:700;
  padding:1px 8px;border-radius:999px}
.section{margin-bottom:22px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;box-shadow:var(--shadow)}
.alert{border:1px solid var(--line);border-left:4px solid var(--info);border-radius:12px;
  padding:14px 16px;margin-bottom:12px;background:var(--card)}
.alert:last-child{margin-bottom:0}
.alert.critical{border-left-color:var(--critical);background:linear-gradient(90deg,var(--critical-soft),var(--card) 48%)}
.alert.warning{border-left-color:var(--warning);background:linear-gradient(90deg,var(--warning-soft),var(--card) 48%)}
.alert.info{border-left-color:var(--info);background:linear-gradient(90deg,var(--info-soft),var(--card) 48%)}
.alert-top{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:6px;flex-wrap:wrap}
.alert-title{font-weight:700;font-size:15px}
.badge{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;
  padding:3px 9px;border-radius:999px}
.badge.critical{background:var(--critical-soft);color:var(--critical)}
.badge.warning{background:var(--warning-soft);color:var(--warning)}
.badge.info{background:var(--info-soft);color:var(--info)}
.badge.ok{background:var(--ok-soft);color:var(--ok)}
.explain{color:var(--ink);opacity:.88;margin:6px 0 10px}
.meta-row{display:flex;gap:14px;flex-wrap:wrap;font-size:12.5px;color:var(--muted)}
.meta-row b{color:var(--ink);font-weight:600}
.chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
.chip{background:var(--chip);color:var(--chip-ink);font-size:12px;padding:3px 9px;border-radius:7px;font-weight:500}
.chip.ev{background:var(--brand-soft);color:var(--brand)}
table{width:100%;border-collapse:collapse}
th{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);font-weight:700;
  text-align:left;padding:8px 10px;border-bottom:1px solid var(--line)}
td{padding:11px 10px;border-bottom:1px solid var(--line);vertical-align:top;font-size:13.5px}
tr:last-child td{border-bottom:none}
.mono{font-variant-numeric:tabular-nums;color:var(--muted);font-size:12.5px;white-space:nowrap}
.cap{font-weight:500}
.empty{color:var(--muted);text-align:center;padding:26px;font-size:13px}
.timeline{position:relative;padding-left:18px}
.timeline:before{content:"";position:absolute;left:5px;top:6px;bottom:6px;width:2px;background:var(--line)}
.titem{position:relative;padding:0 0 14px 6px}
.titem:last-child{padding-bottom:0}
.titem:before{content:"";position:absolute;left:-18px;top:5px;width:9px;height:9px;border-radius:50%;
  background:var(--card);border:2px solid var(--brand)}
.titem.arrive:before{border-color:var(--ok)} .titem.depart:before{border-color:var(--muted)}
.titem.dwell:before{border-color:var(--warning)} .titem.re_entry:before{border-color:var(--brand)}
.ttype{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.tdesc{margin-top:1px}
.dossier{padding:10px 0;border-bottom:1px solid var(--line)}
.split{display:grid;grid-template-columns:1.05fr .95fr;gap:18px}
footer{max-width:1200px;margin:0 auto;padding:8px 24px 32px;color:var(--muted);font-size:12px;opacity:.8}
@media (max-width:960px){.grid{grid-template-columns:repeat(2,1fr)} .split{grid-template-columns:1fr}}
@media (max-width:560px){.grid{grid-template-columns:1fr} .wrap{padding:16px}}
</style></head><body>
<header><div class="head-in">
  <div class="brand">
    <div class="logo">🛰️</div>
    <div><h1>Drone Security Analyst</h1><div class="tag">Patrol review · evidence-linked incident log</div></div>
  </div>
  <div class="ctrls">
    <div class="selector"><label for="scenario">Scenario</label><select id="scenario"></select></div>
    <button class="tbtn" id="themeBtn" title="Switch theme">🌙 Dark</button>
  </div>
</div></header>
<div class="wrap">
  <div class="rangeline" id="meta"></div>
  <div class="grid">
    <div class="card"><div class="k">Frames indexed</div><div class="v" id="mFrames">–</div></div>
    <div class="card"><div class="k">Entities tracked</div><div class="v" id="mTracks">–</div></div>
    <div class="card"><div class="k">Events</div><div class="v" id="mEvents">–</div></div>
    <div class="card" id="alertCard"><div class="k">Alerts raised</div><div class="v" id="mAlerts">–</div></div>
  </div>

  <div class="section"><h2>Security alerts <span class="count" id="alertCount">0</span></h2>
    <div class="panel" id="alerts"></div></div>

  <div class="split section">
    <div><h2>Frame index</h2><div class="panel" style="padding:6px 18px">
      <table><thead><tr><th>Time</th><th>Zone</th><th>What the drone saw</th></tr></thead>
      <tbody id="frames"></tbody></table></div></div>
    <div>
      <h2>Entity dossiers</h2>
      <div class="panel" id="tracks" style="margin-bottom:18px"></div>
      <h2>Event timeline</h2>
      <div class="panel"><div class="timeline" id="events"></div></div>
    </div>
  </div>
</div>
<footer>Generated locally from simulated patrol evidence. Alerts are deterministic and cite their source frames.</footer>
<script>
const RUNS = __DATA__;

const root = document.documentElement;
const themeBtn = document.getElementById('themeBtn');
function setTheme(t){
  root.dataset.theme = t;
  themeBtn.textContent = t === 'dark' ? '☀️ Light' : '🌙 Dark';
  try { localStorage.setItem('droneTheme', t); } catch(e) {}
}
try { setTheme(localStorage.getItem('droneTheme') || 'dark'); } catch(e) { setTheme('dark'); }
themeBtn.addEventListener('click', ()=> setTheme(root.dataset.theme === 'dark' ? 'light' : 'dark'));

const sel = document.getElementById('scenario');
RUNS.forEach((r,i)=>{const o=document.createElement('option');o.value=i;o.textContent=r.name;sel.appendChild(o);});

const RULE_LABEL = {
  loitering: 'Loitering detected',
  after_hours_intrusion: 'After-hours intrusion',
  re_entry: 'Object re-entry',
  telemetry_gap: 'Telemetry gap'
};
const CLASS_ICON = {person:'🚶', vehicle:'🚗', truck:'🚚', animal:'🐾'};

function esc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
function humanize(s){return esc(String(s||'').replace(/_/g,' ').replace(/\\b\\w/g,c=>c.toUpperCase()));}
function timeOf(ts){if(!ts) return '–'; const m=String(ts).match(/T(\\d{2}:\\d{2})/); return m?m[1]:esc(ts);}
function dateOf(ts){if(!ts) return ''; return esc(String(ts).slice(0,10));}
function titleOf(rule){return RULE_LABEL[rule] || humanize(rule);}
function iconOf(cls){return CLASS_ICON[cls] || '•';}
function entityName(e){
  if(!e) return 'Unknown entity';
  return esc(e.label || e.class || 'entity');
}
function eventText(e){
  const d = e.details || {};
  const label = esc(d.label || 'Object');
  switch(e.event_type){
    case 'arrive': return `${label} arrived at ${esc(e.zone)}`;
    case 'depart': return `${label} left ${esc(e.zone)}`;
    case 'dwell': return `${label} remained ${Math.round((d.duration_s||0)/60)} min in ${esc(e.zone)}`;
    case 're_entry': return `${label} re-entered ${esc(e.zone)} (first seen ${timeOf(d.previous_ts)})`;
    default: return `${humanize(e.event_type)} at ${esc(e.zone)}`;
  }
}

function render(){
  const r = RUNS[+sel.value]; if(!r) return;
  const s = r.summary || {};
  const alerts = r.alerts || [], frames = r.frames || [], tracks = r.tracks || [], events = r.events || [];

  document.getElementById('mFrames').textContent = s.frame_count ?? frames.length;
  document.getElementById('mTracks').textContent = s.tracks ?? tracks.length;
  document.getElementById('mEvents').textContent = s.events ?? events.length;
  document.getElementById('mAlerts').textContent = s.alerts ?? alerts.length;
  document.getElementById('alertCount').textContent = alerts.length;
  const ac = document.getElementById('alertCard');
  ac.className = 'card' + (alerts.some(a=>a.severity==='critical') ? ' hot' : alerts.length ? ' warn' : '');

  document.getElementById('meta').innerHTML = [dateOf(s.start_ts), 'Patrol window', timeOf(s.start_ts)+' – '+timeOf(s.end_ts), esc(s.source||'')]
    .filter(Boolean).map((x,i)=> i===0 ? `<span>${x}</span>` : `<span class="dot"></span><span>${x}</span>`).join('');

  document.getElementById('alerts').innerHTML = alerts.length ? alerts.map(a=>{
    const sev = esc(a.severity || 'info');
    const evidence = (a.evidence_frame_ids || []);
    return `<div class="alert ${sev}">
      <div class="alert-top">
        <div class="alert-title">${titleOf(a.rule)}</div>
        <span class="badge ${sev}">${sev}</span>
      </div>
      <div class="explain">${esc(a.explanation)}</div>
      <div class="meta-row">
        <span><b>${timeOf(a.ts)}</b> · ${dateOf(a.ts)}</span>
        <span>Zone <b>${esc(a.zone)}</b></span>
        <span>Entity <b>${entityName(a.entity)}</b></span>
        <span>Confidence <b>${Math.round((a.confidence||0)*100)}%</b></span>
      </div>
      ${evidence.length ? `<div class="chips">${evidence.map(f=>`<span class="chip ev">frame ${esc(f)}</span>`).join('')}</div>` : ''}
    </div>`;
  }).join('') : '<div class="empty">No alerts in this patrol window — no suspicious activity detected.</div>';

  document.getElementById('frames').innerHTML = frames.length ? frames.map(f=>{
    const objs = (f.objects||[]).map(o=>`<span class="chip">${iconOf(o.class)} ${esc(o.label||o.class)}</span>`).join(' ');
    return `<tr><td class="mono">${timeOf(f.ts)}</td><td><span class="chip">${esc(f.zone)}</span></td>
      <td><div class="cap">${esc(f.caption)}</div>${objs?`<div class="chips">${objs}</div>`:''}</td></tr>`;
  }).join('') : '<tr><td colspan="3" class="empty">No indexed frames.</td></tr>';

  document.getElementById('tracks').innerHTML = tracks.length ? tracks.map(t=>{
    const a = t.attributes || {};
    const attrs = Object.entries(a).filter(([,v])=>v).map(([k,v])=>`<span class="chip">${esc(k)}: ${esc(v)}</span>`).join(' ');
    return `<div class="dossier">
      <div style="display:flex;justify-content:space-between;gap:10px;align-items:center">
        <div style="font-weight:600">${iconOf(t.object_class)} ${esc(t.label)}</div>
        <span class="badge ok">${esc(t.object_class)}</span>
      </div>
      <div class="meta-row" style="margin-top:4px">
        <span>${esc(t.track_id)}</span><span>${esc(t.zone)}</span>
        <span>${timeOf(t.first_ts)} – ${timeOf(t.last_ts)}</span>
      </div>${attrs?`<div class="chips">${attrs}</div>`:''}</div>`;
  }).join('') : '<div class="empty">No entities tracked.</div>';

  document.getElementById('events').innerHTML = events.length ? events.map(e=>`
    <div class="titem ${esc(e.event_type)}">
      <div class="ttype">${humanize(e.event_type)} · ${timeOf(e.ts)}</div>
      <div class="tdesc">${eventText(e)}</div>
    </div>`).join('') : '<div class="empty">No events recorded.</div>';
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
