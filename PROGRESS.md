# MiniPi Learning Handoff

## M7 · Context management (current stage)

**Next** Design a minimal offline context-selection approach with Luke. Decide what to preserve from the user's goal, recent work, and tool results; keep each tool call paired with its result. Do not implement M7 before discussing the design.

**Verified** M1 sent a constrained real request and compared HTTP with the SDK. M2–M4 added an offline model interface, file tools, and a bounded agent loop. M5 offline checks demonstrate a scripted test failure, edit, passing rerun, and unauthorized edit rejection. M6 saves and loads message histories, identifies calls without matching results, retries read_file and conditionally recovers edit_file, and continues or returns needs_recovery. Tests cover normal continuation, completed sessions, and simulated interrupted edits. On 2026-12-17, 32 project tests passed offline in an isolated working directory. A separate temporary-file check simulated failure to save an edit result and verified conservative recovery.

**Open** M6 does not automatically recover every tool; ambiguous edits stop for review. Process termination and model-driven repair were not verified with a real model. Session messages can contain private data and the default messages.json is not ignored by Git; keep real traces out of commits. M4's planned bounded real trace remains unverified. M7 behavior and evaluation are not yet designed.

## Decisions

- Keep the original [roadmap](docs/roadmap.svg) and [architecture](docs/architecture.svg) layouts. Shorten English labels to fit the existing boxes. M6 offline learning checks are complete. M7 is the current exercise.

- 2026-12-12: Start MiniPi from one small request, then add the model interface and read-only tools only when the learning path reaches them.
- 2026-12-12: Luke decides behavior, failure handling, stopping conditions, and evaluation expectations. The agent may prepare supporting infrastructure when requested.
- 2026-12-12: Keep this handoff file updated at commit time so another model can continue from verified evidence without exposing private traces.

## How to continue

Keep the current stage at the top. Each stage should state its next action, verified evidence, and open questions. Update the README and diagrams when the stage changes.

See [docs/commits.md](docs/commits.md) for the generated Git snapshot.
