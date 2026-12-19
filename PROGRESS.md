# MiniPi Learning Handoff

## M9 · Controlled experiments (current stage)

**Next** Choose one experimental factor and define a fixed comparison using the M8 evaluation suite. Record success rate, duration, steps, tokens, and cost for each condition.

**Verified** M1 sent a constrained real request and compared HTTP with the SDK. M2–M6 added the offline model interface, file tools, bounded agent loop, test feedback, and selected session recovery. M7 uses a message-count window and grouped tool calls. M8 added isolated fixture workspaces, independent test execution, success-state checks, per-run resource metrics, multi-task summaries, and separate development and holdout suites. Session files used by evaluation are kept inside temporary workspaces. On 2026-12-18, 44 project tests passed offline.

**Open** M7 counts messages, not tokens. A real-model repair and bounded real trace remain unverified. M9 experiment conditions and results are not yet designed.

## Decisions

- Keep the original [roadmap](docs/roadmap.svg) and [architecture](docs/architecture.svg) layouts. Shorten English labels to fit the existing boxes. M8 offline learning checks are complete. M9 is the current exercise.

- 2026-12-12: Start MiniPi from one small request, then add the model interface and read-only tools only when the learning path reaches them.
- 2026-12-12: Luke decides behavior, failure handling, stopping conditions, and evaluation expectations. The agent may prepare supporting infrastructure when requested.
- 2026-12-12: Keep this handoff file updated at commit time so another model can continue from verified evidence without exposing private traces.

## How to continue

Keep the current stage at the top. Each stage should state its next action, verified evidence, and open questions. Update the README and diagrams when the stage changes.

See [docs/commits.md](docs/commits.md) for the generated Git snapshot.
