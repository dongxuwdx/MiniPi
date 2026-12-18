# MiniPi Learning Handoff

## M8 · Independent evaluation (current stage)

**Next** Design a small independent evaluation with Luke: decide what constitutes task success, which checks are separate from the agent's own tests, and how to score a clean run. Discuss the public interface, behavior, and examples before implementing M8.

**Verified** M1 sent a constrained real request and compared HTTP with the SDK. M2–M6 added the offline model interface, file tools, bounded agent loop, test feedback, and selected session recovery. M7 uses a message-count window (default 10), protects system messages and the first user message, keeps assistant tool calls with their results as groups, and selects recent groups that fit. The full message history is retained for session storage. A 17-message scripted example verified a 10-message model input, intact tool group, and full saved history. A separate offline check verified that a 1,200-character read_file result is shortened to 1,000 characters for the model while the original history remains intact. On 2026-12-17, 35 project tests passed offline in an isolated working directory.

**Open** M7 counts messages, not tokens; a tool group that does not fit can be omitted, even if it is the latest. Long read_file output is truncated to its first 1,000 characters rather than selected by relevance; recovering omitted content is deferred. Long-output truncation was checked manually, not by a dedicated persistent test. M6 does not automatically recover every tool; ambiguous edits stop for review. Process termination and model-driven repair have not been verified with a real model. Session messages can contain private data and the default messages.json is not ignored by Git; keep real traces out of commits. M4's planned bounded real trace remains unverified. M8 evaluation behavior and metrics are not yet designed.

## Decisions

- Keep the original [roadmap](docs/roadmap.svg) and [architecture](docs/architecture.svg) layouts. Shorten English labels to fit the existing boxes. M7 offline learning checks are complete. M8 is the current exercise.

- 2026-12-12: Start MiniPi from one small request, then add the model interface and read-only tools only when the learning path reaches them.
- 2026-12-12: Luke decides behavior, failure handling, stopping conditions, and evaluation expectations. The agent may prepare supporting infrastructure when requested.
- 2026-12-12: Keep this handoff file updated at commit time so another model can continue from verified evidence without exposing private traces.

## How to continue

Keep the current stage at the top. Each stage should state its next action, verified evidence, and open questions. Update the README and diagrams when the stage changes.

See [docs/commits.md](docs/commits.md) for the generated Git snapshot.
