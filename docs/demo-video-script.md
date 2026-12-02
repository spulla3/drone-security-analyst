# Demo Video Script (2–4 min, voiceover required)

> Record with QuickTime: **File → New Screen Recording**. Enable microphone. Keep browser + terminal visible.

## 0:00–0:20 — Intro
"Hi, I'm Sidhu Vignesh. This is my FlytBase Drone Security Analyst prototype. It simulates a docked drone's telemetry and frame descriptions, tracks entities over time, indexes evidence in SQLite, generates deterministic alerts, and provides evidence-grounded Q&A."

## 0:20–0:45 — Run scenario (Terminal)
Run:
```bash
cd ~/Documents/drone-security-analyst
PYTHONPATH=src python3 -m analyst.cli run scenarios/night_loiter.json --out data/output/night_loiter
```
Say: "This run produces frames, telemetry, tracks, events, alerts, and an SQLite index. The summary shows 2 alerts for the night loiter scenario."

## 0:45–1:30 — Dashboard (Browser)
Run/open:
```bash
PYTHONPATH=src python3 -m analyst.cli dashboard data/output/night_loiter data/output/truck_reentry --out data/output/dashboard.html
open data/output/dashboard.html
```
Say: "The dashboard is a local review UI. I can switch scenarios. For night loiter, we see two evidence-linked alerts: loitering and after-hours intrusion. Each alert includes severity, time window, zone, entity, confidence, and evidence frame IDs."

## 1:30–2:15 — Frame indexing query (Terminal)
Run:
```bash
PYTHONPATH=src python3 -m analyst.cli frames data/output/truck_reentry/index.db --object F150
```
Say: "This demonstrates frame-by-frame indexing. Querying for F150 returns indexed frames with timestamps, zones, captions, and telemetry. It shows the vehicle entering at 09:00 and returning at 15:00, which supports re-entry detection."

## 2:15–2:45 — Agent Q&A (Terminal)
Run:
```bash
PYTHONPATH=src python3 -m analyst.cli ask data/output/night_loiter/index.db "Summarize what happened"
PYTHONPATH=src python3 -m analyst.cli ask data/output/night_loiter/index.db "Any alerts?"
```
Say: "The agent answers from indexed evidence, not hallucinated context. It summarizes the patrol and reports the triggered alerts."

## 2:45–3:10 — Tests / close
Run:
```bash
PYTHONPATH=src /Users/sidhuvignesh/Library/Python/3.9/bin/pytest -q
```
Say: "I included pytest checks for alert generation and re-entry indexing. With more time, I'd add a real VLM perception adapter, hybrid vector search, and a stronger tool-calling agent. Thank you."
