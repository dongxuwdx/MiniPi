# MiniPi Learning Handoff

## M5 · Test feedback (current stage)

**Next** On `m4-agent-loop`, design a constrained test executor that can run offline project tests, return failures to the model, and demonstrate one isolated repair plus an independent rejection case.

**Verified** M1 produced a constrained raw HTTP request and an SDK comparison. M2 preserves raw response dictionaries, parses text, tool calls, and malformed responses, and uses a scripted `FakeModel`. M3 file tools passed offline checks for authorized and unauthorized paths, missing files, directories, recursive matches, exact replacement, overwrite protection, unknown tools, and missing arguments. M4 connects `FakeModel.complete(messages)`, response parsing, ordered dispatch through `dispatch_tool`, assistant and tool history updates, tool error feedback, malformed JSON argument handling, immediate text completion, and bounded turns that preserve the last model response. Luke confirmed all M4 tests pass after the final changes. No network request was sent during M2–M4 verification. `.env` and local response output are ignored by Git.

**Open** M5 behavior and test-executor limits are not yet designed. The old raw HTTP and SDK examples remain comments for learning and are not executed.

## Decisions

- Keep the original [roadmap](docs/roadmap.svg) and [architecture](docs/architecture.svg) layouts. Shorten English labels to fit the existing boxes. M4 is complete. M5 is the current exercise.

- 2026-12-12: Start MiniPi from one small request, then add the model interface and read-only tools only when the learning path reaches them.
- 2026-12-12: Luke decides behavior, failure handling, stopping conditions, and evaluation expectations. The agent may prepare supporting infrastructure when requested.
- 2026-12-12: Keep this handoff file updated at commit time so another model can continue from verified evidence without exposing private traces.

## How to continue

Keep the current stage at the top. Each stage should state its next action, verified evidence, and open questions. Update the README and diagrams when the stage changes.

See [docs/commits.md](docs/commits.md) for the generated Git snapshot.
