import json

from main import group_messages, run_agent, select_context


def test_select_context_preserves_goal_and_recent_messages():
    messages = [
        {"role": "system", "content": "Follow the rules."},
        {"role": "user", "content": "Fix the function."},
        {"role": "assistant", "content": "Old response."},
        {"role": "user", "content": "Keep it simple."},
        {"role": "assistant", "content": "Latest response."},
    ]

    result = select_context(messages, max_messages=4)

    assert result["ok"] is True
    assert result["messages"] == [messages[0], messages[1], messages[3], messages[4]]
    assert len(messages) == 5


def test_group_messages_keeps_tool_calls_and_results_together():
    messages = [
        {"role": "user", "content": "Inspect the project."},
        {"role": "assistant", "tool_calls": [{"id": "call-1"}, {"id": "call-2"}]},
        {"role": "tool", "tool_call_id": "call-1", "content": "File contents"},
        {"role": "tool", "tool_call_id": "call-2", "content": "Search results"},
        {"role": "assistant", "content": "Done."},
    ]

    result = group_messages(messages)

    assert result["ok"] is True
    assert result["groups"] == [[messages[0]], messages[1:4], [messages[4]]]


def test_run_agent_limits_long_context_but_saves_full_history(tmp_path):
    messages = [
        {"role": "system", "content": "Follow the rules."},
        {"role": "user", "content": "Fix the function."},
    ]
    messages.extend(
        {"role": "assistant", "content": f"Old update {index}"}
        for index in range(12)
    )
    messages.extend([
        {"role": "assistant", "tool_calls": [{"id": "call-1"}, {"id": "call-2"}]},
        {"role": "tool", "tool_call_id": "call-1", "content": "First result"},
        {"role": "tool", "tool_call_id": "call-2", "content": "Second result"},
    ])
    original_messages = list(messages)
    session_file = tmp_path / "session.json"

    class RecordingModel:
        def __init__(self):
            self.received = None

        def complete(self, context):
            self.received = list(context)
            return {"choices": [{
                "message": {"role": "assistant", "content": "Done."},
                "finish_reason": "stop",
            }]}

    model = RecordingModel()
    result = run_agent(model, messages, [str(tmp_path)], max_turns=1, session_path=session_file)

    assert result["kind"] == "text"
    assert len(model.received) == 10
    assert model.received[:2] == original_messages[:2]
    assert model.received[-3:] == original_messages[-3:]
    saved_messages = json.loads(session_file.read_text(encoding="utf-8"))
    assert saved_messages[:-1] == original_messages
    assert saved_messages[-1]["content"] == "Done."
