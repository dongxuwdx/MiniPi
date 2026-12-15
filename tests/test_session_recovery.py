import json

from main import load_messages, save_messages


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


def test_load_messages_reads_saved_history(tmp_path):
    session_file = tmp_path / "session.json"
    messages = [{"role": "user", "content": "Hello"}]
    session_file.write_text(json.dumps(messages), encoding="utf-8")

    result = load_messages(session_file)

    assert result["ok"] is True
    assert result["messages"] == messages
