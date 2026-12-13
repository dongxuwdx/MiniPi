# MiniPi

MiniPi is a from-scratch learning project for building a coding agent. The goal is to rebuild its core loop from an empty directory, explain every decision, and use experiments to test whether changes help.

## Current stage: M1

M1 sends one constrained chat request to DeepSeek, inspects the raw response, extracts the assistant message, and compares a hand-written HTTP request with the OpenAI-compatible SDK. The request reads `DEEPSEEK_API_KEY` from `.env`, uses a 10-second timeout, limits output to 100 tokens, and disables SDK retries.

The raw response contains the model text at `choices[0].message.content`, a chat completion identifier at the top-level `id`, usage data in `usage`, and backend metadata such as `system_fingerprint`.

The code currently contains both calling styles for comparison. Do not run the whole file casually: doing so would send two requests. The next step is M2, where the model interface will distinguish plain text from tool calls.

## Learning roadmap

| Stage | Main decision | Evidence |
| --- | --- | --- |
| M1 Model request | Build the HTTP request, extract the answer, and compare the SDK | One redacted real request and an offline runnable checkout |
| M2 Model interface | Preserve text and tool-call information; add a scripted fake model | Offline checks for both response types |
| M3 File tools | Define safe read, search, edit, list, and write boundaries | Offline checks for normal, invalid, and out-of-scope paths |
| M4 Agent loop | Update history, execute tools, stop, and recover from errors | A bounded real trace plus offline failure simulations |
| M5 Test feedback | Run a constrained test executor and return failures to the model | One isolated repair demonstration and an independent rejection test |
| M6 Session recovery | Record events and choose safe recovery points | Normal recovery and interrupted-edit simulation |
| M7 Context management | Measure history and decide what to retain | Long-history checks with paired calls and results |
| M8 Independent evaluation | Design tasks, scoring, and metrics | Clean runs with a fixed development and holdout split |
| M9 Controlled experiments | Change one design at a time and compare results | Success, token, time, and cost measurements |
| M10 Reproduction | Rebuild the minimal loop and document evidence | A clean reproduction and a failure analysis |

The formal evaluation plan is intentionally reserved for M8. It is a plan, not evidence that those API calls have been run or authorized.

## Working agreement

Luke makes decisions about model behavior, tools, history, stopping, recovery, and evaluation. The agent gives hints first and prepares supporting infrastructure when requested. Real requests are explicit, limited, and never include keys in the repository.

See [PROGRESS.md](PROGRESS.md) for the current handoff, [AGENTS.md](AGENTS.md) for project rules, and [docs/commits.md](docs/commits.md) for the generated Git snapshot.
