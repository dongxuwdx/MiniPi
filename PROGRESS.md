# MiniPi Learning Handoff

## M1 · First model request (urllib verified, SDK comparison pending)

**Next** Compare the SDK draft with the verified `urllib` request. Keep the same model, message, output limit, timeout, and retry policy. Do not send another real request unless Luke explicitly chooses to do so. Keep only redacted records and confirm that the previously exposed API key was revoked and replaced.

**Verified** The standalone repository and learning roadmap are established. Luke verified a constrained raw HTTP request and identified the assistant content at `choices[0].message.content`, the top-level chat completion `id`, `usage`, and `system_fingerprint`. The request uses `urllib`, asks the model to reply only with MiniPi, limits output to 100 tokens, and uses a 10-second timeout. The SDK draft uses the same model and message, loads `.env`, sets `timeout=10`, and sets `max_retries=0`; it has not been run. `.env` is ignored by Git. A key was accidentally exposed during debugging; it must be revoked and replaced, and no key is recorded here.

**Open** Complete the SDK comparison without sending an unnecessary second request. Keep the two calling styles from being executed together accidentally. Next, explain how the model interface represents plain text and tool calls.

## Decisions

- 2026-12-12: Start MiniPi from one small request, then add the model interface and read-only tools only when the learning path reaches them.
- 2026-12-12: Luke decides behavior, failure handling, stopping conditions, and evaluation expectations. The agent may prepare supporting infrastructure when requested.
- 2026-12-12: Keep this handoff file updated at commit time so another model can continue from verified evidence without exposing private traces.

## How to continue

Keep the current stage at the top. Each stage should state its next action, verified evidence, and open questions. Update the README and diagrams when the stage changes.

See [docs/commits.md](docs/commits.md) for the generated Git snapshot.
