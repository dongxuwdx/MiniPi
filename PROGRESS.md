# MiniPi Learning Handoff

## M10 · Reproduction (current stage)

**Next** Rebuild the minimal loop from a clean checkout and document which decisions and evidence are necessary for reproduction.

**Verified** M1 sent a constrained real request and compared HTTP with the SDK. M2–M6 added the offline model interface, file tools, bounded agent loop, test feedback, and selected session recovery. M7 uses a message-count window and grouped tool calls. M8 added isolated fixture workspaces, independent test execution, success-state checks, per-run resource metrics, multi-task summaries, and separate development and holdout suites. M9 added controlled conditions, independent model instances, metric comparison, validation, a delayed-fix turn-budget experiment, and JSON result saving. On 2026-12-18, 51 project tests passed offline.

**Open** M7 counts messages, not tokens. A real-model repair and bounded real trace remain unverified. M10 reproduction evidence is not yet collected.

## Decisions

- 2026-12-18: Luke reviewed the rendered [roadmap](docs/roadmap.svg) and [architecture](docs/architecture.svg). Both show M10 as the current stage alongside M8 and M9. The architecture shows the JSON report as an output of M9.

- 2026-12-12: Start MiniPi from one small request, then add the model interface and read-only tools only when the learning path reaches them.
- 2026-12-12: Luke decides behavior, failure handling, stopping conditions, and evaluation expectations. The agent may prepare supporting infrastructure when requested.
- 2026-12-12: Keep this handoff file updated at commit time so another model can continue from verified evidence without exposing private traces.

## How to continue

Keep the current stage at the top. Each stage should state its next action, verified evidence, and open questions. Update the README and diagrams when the stage changes.

See [docs/commits.md](docs/commits.md) for the generated Git snapshot.
