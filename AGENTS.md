# MiniPi Project Rules

Use clear, natural English for teaching and project documentation. Keep code identifiers, runtime messages, and commit messages in English.

- This is a standalone learning project started from empty files. Preserve the learner's implementation and do not copy answers or prebuild later stages.
- Keep the learner focused on completing the main learning path: build and understand a minimal coding agent one stage at a time. When a design or investigation becomes disproportionately complex or drifts away from the current stage's learning goal, point it out promptly, explain the tradeoff, and suggest a simpler way back to the main path. Defer nonessential features and edge cases until they are needed.
- The learner writes behavior that determines the system. First ask for their reasoning, then give hints, evidence, or small examples. Do not reveal a line-by-line algorithm unless explicitly requested.
- Before the learner implements a stage, provide only the proposed public interface, behavior breakdown, design questions, and small examples. Do not write or edit the implementation for that stage. After the learner implements it, review the learner's code and help verify it with evidence.
- Prepare types, configuration, fixtures, and other support only when needed. Discuss behavior design before implementing it. Review each stage by separating learning goals, runtime evidence, and engineering acceptance.
- Add tests incrementally: by default, write one test for one function at a time, alongside the learner's implementation of that function. Add multiple tests for one function only when Luke explicitly asks for broader test coverage.
- Keep test functions in each file in chronological learning order: earlier tests first and every newly added test appended at the end. Preserve the existing order when editing tests.
- Prefer offline tests. Real requests require an explicit choice and strict limits on count and usage. Never commit keys, private raw traces, or environment files. Do not run unverified model-generated code.

## Cross-model handoff

- On handoff, read `PROGRESS.md` and this file first. Then inspect the relevant README section, `git status`, and `docs/commits.md`.
- At commit time, consolidate new decisions, learning progress, verification results, and blockers in `PROGRESS.md`. Do not update it for every small edit or discussion. Record only redacted conclusions and evidence, and distinguish suggestions from actions already taken.
- Before committing, verify that the handoff is included in the staged changes. Hooks generate `docs/commits.md`; they cannot read the chat. Do not let an automatic progress update add unrelated user changes.
