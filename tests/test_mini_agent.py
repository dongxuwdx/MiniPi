from mini_agent import agent_loop, call_model, read_file


def test_read_file_reports_missing_file(tmp_path):
    path = str(tmp_path / "missing.txt")

    result = read_file(path)

    assert result["success"] is False
    assert result["path"] == path
    assert result["error"]


def test_call_model_requests_file_then_returns_tool_content():
    messages = [{"role": "user", "content": "Read calculator.py"}]
    request = call_model(messages)
    assert request == {
        "type": "tool_call",
        "name": "read_file",
        "arguments": {"path": "calculator.py"},
    }

    source = "def subtract(a, b):\n    return a - b\n"
    messages.append({"role": "assistant", "tool_calls": [request]})
    messages.append({"role": "tool", "content": source})
    assert call_model(messages) == {"type": "text", "content": source}


def test_agent_loop_returns_file_contents_in_two_turns(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    source = "def multiply(a, b):\n    return a * b\n"
    (tmp_path / "calculator.py").write_text(source, encoding="utf-8")

    result = agent_loop("Read calculator.py", max_turns=2)

    assert result == {"success": True, "content": source, "steps": 2}
