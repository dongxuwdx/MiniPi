# MiniPi Learning Handoff

## M10 · Reproduction (complete)

**Complete** All ten learning stages are complete. On 2026-12-21, a clean checkout of `1382c0b` passed 51 tests in a fresh virtual environment. The scripted repair failed with five turns and succeeded in seven calls with a ten-turn budget.

The rebuilt loop in [mini_agent.py](mini_agent.py) read a temporary file and returned its exact contents in two model calls. The missing-file handler now reports the original error without referencing unassigned content. All 54 offline tests passed with the three new checks.

**Verified** M1 sent a constrained real request and compared HTTP with the SDK. M2–M6 added the offline model interface, file tools, bounded agent loop, test feedback, and selected session recovery. M7 uses a message-count window and grouped tool calls. M8 added isolated fixture workspaces, independent test execution, success-state checks, per-run resource metrics, multi-task summaries, and separate development and holdout suites. M9 added controlled conditions, independent model instances, metric comparison, validation, a delayed-fix turn-budget experiment, and JSON result saving. On 2026-12-18, 51 project tests passed offline.

**Limits** M7 uses a message count. A real-model repair and bounded real trace remain unverified.

## Decisions

- 2026-12-21: The [roadmap](docs/roadmap.svg) and [architecture](docs/architecture.svg) mark M10 complete. The architecture shows the JSON report as an output of M9.

- 2026-12-12: Start MiniPi from one small request, then add the model interface and read-only tools only when the learning path reaches them.
- 2026-12-12: Luke decides behavior, failure handling, stopping conditions, and evaluation expectations. The agent may prepare supporting infrastructure when requested.
- 2026-12-12: Keep this handoff file updated at commit time so another model can continue from verified evidence without exposing private traces.

## How to continue

Keep the current stage at the top. Each stage should state its next action, verified evidence, and open questions. Update the README and diagrams when the stage changes.

See [docs/commits.md](docs/commits.md) for the generated Git snapshot.
