from main import group_messages, select_context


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
