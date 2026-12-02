# AI Usage Log

Record how AI tools were used during the assignment. Be specific about what was accepted, modified, or rejected.

| Time | Tool | Prompt / Task | Output used | What I changed / verified |
|---|---|---|---|---|
| 2026-12-02 | OpenCode/Big Pickle | Scaffold prototype (sim, tracker, index, rules, agent, tests, docs) | Initial project structure + passing tests | Reviewed generated code, ran scenarios, fixed truck query matching, verified pytest output |
| 2026-12-02 | OpenCode/Big Pickle | Add CLI `frames` query for indexed evidence | Added `frames` command in `src/analyst/cli.py` | Ran F150 and main_gate time-window queries; verified results; pytest 2 passed; pushed e57cfc1 |
| 2026-12-02 | OpenCode/Big Pickle | Add local HTML dashboard for scenario outputs | `dashboard.py` + `dashboard` CLI command | Regenerated dashboard, verified dark/light toggle, confirmed no raw JSON `<pre>` blocks, pytest still passing |
| 2026-12-02 | OpenCode/Big Pickle | Draft submission documentation | README, submission report, demo script | Reviewed for accuracy against actual commands/outputs; kept claims aligned with implemented prototype; removed/avoided unimplemented claims |
