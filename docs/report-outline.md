# Report Outline (export to PDF for submission)

## 1. Problem and approach
- Brief problem statement
- Assumptions (simulated frames/telemetry, rule-based alerts, SQLite index)

## 2. Architecture
- Pipeline diagram (from docs/architecture.md)
- Component responsibilities
- Alert contract / evidence model

## 3. Results / examples
- Night loiter scenario: alert(s), evidence frames, telemetry
- Truck re-entry scenario: indexed frames, re-entry event
- Agent Q&A examples (summary, alerts, object/event query)

## 4. Validation
- Test cases and pytest results
- What was manually verified
- Known limitations

## 5. AI tool usage
- Tools used (Claude Code/Cursor/Windsurf/ChatGPT/etc.)
- Where AI helped
- Where human review/correction was needed

## 6. What I would improve with more time
- Real VLM perception adapter
- Hybrid vector+symbolic retrieval
- LangChain tool-calling with citations
- Scalability/load test and dashboard/video replay UI
