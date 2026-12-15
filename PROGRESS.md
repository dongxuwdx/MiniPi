# MiniPi Learning Handoff

## M6 · Session recovery (current stage)

**Next** Design the smallest offline session record and recovery flow with Luke. Decide which events to keep, how to identify a safe stopping point, and what to do after an interrupted edit before implementing the stage.

**Verified** M1 sent a constrained real request and compared HTTP with the SDK. M2–M4 added response parsing, a scripted model, file tools, and a bounded agent loop, verified offline. M5 runs configured pytest files in a fresh Python process and returns results to the model. Offline tests demonstrate a scripted failure, edit, and passing rerun, plus rejection of an edit outside the authorized directory. On 2026-12-15, 24 project tests passed. The repair was scripted; no real model independently chose the repair during M5 verification.

**Open** M6 event contents, persistence, safe recovery points, and interrupted-edit behavior have not been designed or verified. M4's roadmap still lists a bounded real trace as planned evidence; the offline tests do not establish that it happened. The old HTTP and SDK examples remain comments and are not executed.

## Decisions

- Keep the original [roadmap](docs/roadmap.svg) and [architecture](docs/architecture.svg) layouts. Shorten English labels to fit the existing boxes. M5 offline learning checks are complete. M6 is the current exercise.

- 2026-12-12: Start MiniPi from one small request, then add the model interface and read-only tools only when the learning path reaches them.
- 2026-12-12: Luke decides behavior, failure handling, stopping conditions, and evaluation expectations. The agent may prepare supporting infrastructure when requested.
- 2026-12-12: Keep this handoff file updated at commit time so another model can continue from verified evidence without exposing private traces.

## How to continue

Keep the current stage at the top. Each stage should state its next action, verified evidence, and open questions. Update the README and diagrams when the stage changes.

See [docs/commits.md](docs/commits.md) for the generated Git snapshot.
