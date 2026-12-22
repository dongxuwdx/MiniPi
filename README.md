# MiniPi

MiniPi is a from-scratch learning project for building a coding agent. The goal is to rebuild its core loop from an empty directory, explain every decision, and use experiments to test whether changes help.

## M1–M10 complete

M1 sent one constrained chat request to DeepSeek, inspected the raw response, extracted the assistant message, and compared a hand-written HTTP request with the OpenAI-compatible SDK. M2 added a response parser and scripted fake model. M3 added safe file tools and a fixed dispatcher, all verified offline.

The raw response contains the model text at `choices[0].message.content`, a chat completion identifier at the top-level `id`, usage data in `usage`, and backend metadata such as `system_fingerprint`.

The old HTTP and SDK examples remain as comments for learning. M4 connected the offline model, tools, history, and bounded agent loop. M5 added test feedback: offline checks cover a scripted failure and repair, followed by a passing test, and an unauthorized edit rejection. A real model has not independently performed that repair. M6 added offline session recording and recovery for selected tool calls. M7 added a message-count window, grouped tool calls with their results, and truncation of long file-read results. M8 added independent evaluation and M9 added controlled experiments. M10 reproduced the offline suite and rebuilt the core loop in [mini_agent.py](mini_agent.py).

## Offline tests

From the repository root, use the same Python environment in your terminal and VS Code.

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -v
```

Each test gets a fresh message history and a temporary directory. The scripted model makes no network requests. To step through a tool call, set a breakpoint at `dispatch_tool(...)` inside `run_agent` and choose **Debug Test** for `test_tool_result_history_contains_assistant_call_then_tool_result` in the VS Code Testing panel.

## M10 reproduction

A clean checkout of `1382c0b` passed all 51 baseline tests in a fresh virtual environment with Python 3.13.16 and pytest 9.2.0. The scripted repair failed at five turns and finished in seven calls with a ten-turn budget.

The M10 working tree passed 54 tests. Run `python -m pytest -q tests/test_mini_agent.py` to repeat the three new checks. In the end-to-end check, the scripted model requests `calculator.py` on the first turn. The loop reads the temporary file and sends its contents back as a tool message. The second turn returns the exact source text.

### Failure analysis

Opening a missing file raised `FileNotFoundError` before `content` had a value. The exception handler then tried to return `content`, raising `UnboundLocalError` and hiding the original failure. The handler now returns the path and error message. The regression test checks that the caller receives a failure result with both fields.

## Architecture

[![MiniPi agent loop, evaluation, and experiment reports.](docs/architecture.svg)](docs/architecture.svg)

M5 feeds test results back into the loop. M8 runs each task in a fresh workspace and reruns the configured tests after the agent stops. M9 compares experimental conditions and saves summary metrics as JSON.

## Learning roadmap

[![MiniPi learning roadmap. All ten stages are complete.](docs/roadmap.svg)](docs/roadmap.svg)

| Stage | Main decision | Evidence |
| --- | --- | --- |
| M1 Model request | Build the HTTP request, extract the answer, and compare the SDK | One redacted real request and an offline runnable checkout |
| M2 Model interface | Preserve text and tool-call information; add a scripted fake model | Offline checks for both response types |
| M3 File tools | Define safe read, search, edit, list, and write boundaries | Offline checks for normal, invalid, and out-of-scope paths |
| M4 Agent loop | Update history, execute tools, stop, and recover from errors | Offline tool calls, failures, and turn limits |
| M5 Test feedback | Run a constrained test executor and return failures to the model | One isolated repair demonstration and an independent rejection test |
| M6 Session recovery | Record events and choose safe recovery points | Normal recovery and interrupted-edit simulation |
| M7 Context management | Measure history and decide what to retain | Long-history checks with paired calls and results |
| M8 Independent evaluation | Design tasks, scoring, and metrics | Clean runs with a fixed development and holdout split |
| M9 Controlled experiments | Change one design at a time and compare results | Success, token, time, and cost measurements |
| M10 Reproduction | Rebuild the minimal loop and document evidence | Clean checkout, two-turn file read, and missing-file regression |

In the offline M9 exercise, a scripted model wrote the fix on turn six. It failed with a five-turn budget and finished in seven calls with a ten-turn budget. Real-model repair remains unverified.

## Working agreement

Luke makes decisions about model behavior, tools, history, stopping, recovery, and evaluation. The agent gives hints first and prepares supporting infrastructure when requested. Real requests are explicit, limited, and never include keys in the repository.

See [PROGRESS.md](PROGRESS.md) for the current handoff, [AGENTS.md](AGENTS.md) for project rules, and [docs/commits.md](docs/commits.md) for the generated Git snapshot.
