# MiniPi Learning Handoff

## M3 · File tools (offline verification complete)

**Next** The local `m4-agent-loop` branch already exists. Bring it up to date with `main` before starting M4. Connect the scripted model interface to tool dispatch, history updates, stopping conditions, and bounded error recovery.

**Verified** M1 produced a constrained raw HTTP request and an SDK comparison. M2 keeps raw response dictionaries, parses text, tool calls, and malformed responses, and uses a `FakeModel` that returns scripted responses through `complete(messages)`. M3 added `read_file`, `list_directory`, recursive `search_content`, exact-once `edit_file`, safe `write_file`, and `dispatch_tool`. Offline checks covered authorized and unauthorized paths, missing files, directories, recursive matches, exact replacement, overwrite protection, unknown tools, and missing arguments. No network request was sent during M2 or M3 verification. `.env` and the local `response.json` output are ignored by Git.

**Open** M4 must define how a model response becomes a tool call, how tool results are appended to history, and how the loop stops after a bounded number of turns. The old raw HTTP and SDK examples remain comments for learning and are not executed.

## Decisions

- The [architecture diagram](docs/architecture.svg) distinguishes offline M2 and M3 components from planned M4 connections. Checked the labels against main.py and inspected the rendered SVG at README width. No runtime behavior changed.

- 2026-12-12: Start MiniPi from one small request, then add the model interface and read-only tools only when the learning path reaches them.
- 2026-12-12: Luke decides behavior, failure handling, stopping conditions, and evaluation expectations. The agent may prepare supporting infrastructure when requested.
- 2026-12-12: Keep this handoff file updated at commit time so another model can continue from verified evidence without exposing private traces.

## How to continue

Keep the current stage at the top. Each stage should state its next action, verified evidence, and open questions. Update the README and diagrams when the stage changes.

See [docs/commits.md](docs/commits.md) for the generated Git snapshot.
