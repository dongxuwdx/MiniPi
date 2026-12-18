import json

from main import load_messages, recover_edit_file, resume_session, save_messages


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


def test_resume_reports_pending_tool_call_without_running_model(tmp_path):
    session_file = tmp_path / "session.json"
    tool_call = {"id": "call-1", "function": {"name": "edit_file"}}
    messages = [{"role": "assistant", "tool_calls": [tool_call]}]
    session_file.write_text(json.dumps(messages), encoding="utf-8")

    class ModelThatMustNotRun:
        def complete(self, messages):
            raise AssertionError("The model must not run before recovery")

    result = resume_session(session_file, ModelThatMustNotRun(), [str(tmp_path)], 2)

    assert result["kind"] == "needs_recovery"
    assert result["pending_tool_calls"] == [tool_call]


def test_recover_edit_file_retries_unchanged_content(tmp_path):
    target = tmp_path / "calculator.py"
    target.write_text("return a - b\n", encoding="utf-8")
    tool_call = {
        "id": "call-1",
        "function": {
            "name": "edit_file",
            "arguments": json.dumps({
                "path": str(target),
                "old_text": "return a - b",
                "new_text": "return a + b",
            }),
        },
    }

    result = recover_edit_file(tool_call, [str(tmp_path)])

    assert result["ok"] is True
    assert target.read_text(encoding="utf-8") == "return a + b\n"


def test_resume_recovers_interrupted_edit_and_continues(tmp_path):
    target = tmp_path / "calculator.py"
    target.write_text("return a - b\n", encoding="utf-8")
    session_file = tmp_path / "session.json"
    tool_call = {
        "id": "edit-1",
        "type": "function",
        "function": {
            "name": "edit_file",
            "arguments": json.dumps({
                "path": str(target),
                "old_text": "return a - b",
                "new_text": "return a + b",
            }),
        },
    }
    messages = [{"role": "assistant", "content": None, "tool_calls": [tool_call]}]
    session_file.write_text(json.dumps(messages), encoding="utf-8")

    class RecordingModel:
        def complete(self, messages):
            # The recovered tool result must be saved before the model continues.
            saved_messages = json.loads(session_file.read_text(encoding="utf-8"))
            assert saved_messages == messages
            assert saved_messages[-1]["tool_call_id"] == "edit-1"
            assert json.loads(saved_messages[-1]["content"])["ok"] is True
            return {
                "choices": [{
                    "message": {"role": "assistant", "content": "Edit completed."},
                    "finish_reason": "stop",
                }]
            }

    result = resume_session(session_file, RecordingModel(), [str(tmp_path)], 1)

    assert result["kind"] == "text"
    assert target.read_text(encoding="utf-8") == "return a + b\n"
    saved_messages = json.loads(session_file.read_text(encoding="utf-8"))
    assert saved_messages[-1]["content"] == "Edit completed."


def test_resume_does_not_repeat_an_already_applied_edit(tmp_path):
    target = tmp_path / "greeting.txt"
    target.write_text("hello!", encoding="utf-8")
    session_file = tmp_path / "session.json"
    tool_call = {
        "id": "edit-1",
        "type": "function",
        "function": {
            "name": "edit_file",
            "arguments": json.dumps({
                "path": str(target),
                "old_text": "hello",
                "new_text": "hello!",
            }),
        },
    }
    messages = [{"role": "assistant", "content": None, "tool_calls": [tool_call]}]
    session_file.write_text(json.dumps(messages), encoding="utf-8")

    class ModelThatMustNotRun:
        def complete(self, messages):
            raise AssertionError("The model must wait for the edit to be reviewed")

    result = resume_session(session_file, ModelThatMustNotRun(), [str(tmp_path)], 1)

    assert result["kind"] == "needs_recovery"
    assert result["error"]["code"] == "needs_review"
    assert target.read_text(encoding="utf-8") == "hello!"
    assert json.loads(session_file.read_text(encoding="utf-8")) == messages


def test_resume_completed_session_does_not_call_model(tmp_path):
    session_file = tmp_path / "session.json"
    messages = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hello!"},
    ]
    session_file.write_text(json.dumps(messages), encoding="utf-8")

    class ModelThatMustNotRun:
        def complete(self, messages):
            raise AssertionError("A completed session must not call the model")

    result = resume_session(session_file, ModelThatMustNotRun(), [str(tmp_path)], 1)

    assert result["kind"] == "completed"
    assert result["messages"] == messages


def test_resume_continues_after_saved_tool_result(tmp_path):
    session_file = tmp_path / "session.json"
    messages = [
        {"role": "user", "content": "Read the file."},
        {
            "role": "assistant",
            "content": None,
            "tool_calls": [{"id": "read-1", "function": {"name": "read_file"}}],
        },
        {
            "role": "tool",
            "tool_call_id": "read-1",
            "content": json.dumps({"ok": True, "content": "Hello"}),
        },
    ]
    session_file.write_text(json.dumps(messages), encoding="utf-8")

    class RecordingModel:
        def __init__(self):
            self.received = None

        def complete(self, history):
            self.received = list(history)
            return {
                "choices": [{
                    "message": {"role": "assistant", "content": "The file says hello."},
                    "finish_reason": "stop",
                }]
            }

    model = RecordingModel()
    result = resume_session(session_file, model, [str(tmp_path)], 1)

    assert model.received == messages
    assert result["kind"] == "text"
    saved_messages = json.loads(session_file.read_text(encoding="utf-8"))
    assert saved_messages[-1]["content"] == "The file says hello."
