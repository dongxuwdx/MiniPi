import json

from main import save_messages


def test_save_messages_replaces_previous_history(tmp_path):
    session_file = tmp_path / "session.json"
    session_file.write_text(json.dumps([{"role": "user", "content": "old"}]))
    messages = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi"},
    ]

    result = save_messages(session_file, messages)

    assert result["ok"] is True
    assert json.loads(session_file.read_text(encoding="utf-8")) == messages
