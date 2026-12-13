# MiniPi Learning Handoff

## M2 · Model interface (offline verification complete)

**Next** Start M3 by defining a safe read-only file tool. Keep the model interface offline while designing the tool boundary.

**Verified** M1 produced a constrained raw HTTP request and an SDK comparison. M2 now keeps raw response dictionaries, parses text, tool calls, and malformed responses, and uses a `FakeModel` that returns scripted responses through `complete(messages)`. Offline execution produced `text`, `tool_calls`, `error`, and `error`; the final error preserved `script_exhausted`. No network request was sent during M2 verification. `.env` and the local `response.json` output are ignored by Git.

**Open** M3 must define path boundaries and the read tool's error behavior before adding search or edits. The old raw HTTP and SDK examples remain comments for learning and are not executed.

## Decisions

- 2026-12-12: Start MiniPi from one small request, then add the model interface and read-only tools only when the learning path reaches them.
- 2026-12-12: Luke decides behavior, failure handling, stopping conditions, and evaluation expectations. The agent may prepare supporting infrastructure when requested.
- 2026-12-12: Keep this handoff file updated at commit time so another model can continue from verified evidence without exposing private traces.

## How to continue

Keep the current stage at the top. Each stage should state its next action, verified evidence, and open questions. Update the README and diagrams when the stage changes.

See [docs/commits.md](docs/commits.md) for the generated Git snapshot.
