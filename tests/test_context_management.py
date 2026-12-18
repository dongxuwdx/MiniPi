from main import select_context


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
