import json

import pytest

from main import run_agent


class RecordingModel:
    """Return scripted responses and keep each input history for inspection."""

    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def complete(self, messages):
        self.calls.append([dict(message) for message in messages])
        return self.responses.pop(0)


def text_response(response_id, content):
    return {
        "id": response_id,
        "choices": [
            {
                "message": {
                    "role": "assistant",
                    "content": content,
                },
                "finish_reason": "stop",
            }
        ],
    }


def tool_response(response_id, calls):
    return {
        "id": response_id,
        "choices": [
            {
                "message": {
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [
                        {
                            "id": call_id,
                            "type": "function",
                            "function": {
                                "name": name,
                                "arguments": json.dumps(arguments),
                            },
                        }
                        for call_id, name, arguments in calls
                    ],
                },
                "finish_reason": "tool_calls",
            }
        ],
    }


@pytest.fixture
def initial_messages():
    return [{"role": "user", "content": "Inspect the practice files."}]


@pytest.fixture
def authorized_roots(tmp_path):
    (tmp_path / "note.txt").write_text("Practice note.", encoding="utf-8")
    return [str(tmp_path)]


@pytest.fixture(autouse=True)
def isolate_session_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)


def test_text_response_stops_immediately(initial_messages, authorized_roots):
    model = RecordingModel([text_response("text-1", "Done.")])

    result = run_agent(
        model,
        initial_messages,
        authorized_roots,
        max_turns=3,
    )

    assert result["kind"] == "text"
    assert result["content"] == "Done."
    assert len(model.calls) == 1


def test_tool_result_history_contains_assistant_call_then_tool_result(
    initial_messages, authorized_roots, tmp_path
):
    model = RecordingModel(
        [
            tool_response(
                "tool-1",
                [
                    (
                        "call-read-1",
                        "read_file",
                        {"path": str(tmp_path / "note.txt")},
                    )
                ],
            ),
            text_response("text-2", "I read the file."),
        ]
    )

    result = run_agent(
        model,
        initial_messages,
        authorized_roots,
        max_turns=2,
    )

    assert result["kind"] == "text"
    assert len(model.calls) == 2

    second_history = model.calls[1]
    assert second_history[1]["role"] == "assistant"
    assert "tool_calls" in second_history[1]
    assert second_history[2]["role"] == "tool"
    assert second_history[2]["tool_call_id"] == "call-read-1"

    tool_result = json.loads(second_history[2]["content"])
    assert tool_result["ok"]


def test_multiple_tool_calls_keep_their_order(
    initial_messages, authorized_roots, tmp_path
):
    model = RecordingModel(
        [
            tool_response(
                "tool-2",
                [
                    (
                        "call-read-1",
                        "read_file",
                        {"path": str(tmp_path / "note.txt")},
                    ),
                    (
                        "call-list-1",
                        "list_directory",
                        {"path": str(tmp_path)},
                    ),
                ],
            ),
            text_response("text-3", "I inspected both."),
        ]
    )

    result = run_agent(
        model,
        initial_messages,
        authorized_roots,
        max_turns=2,
    )

    assert result["kind"] == "text"
    second_history = model.calls[1]
    assert [message["tool_call_id"] for message in second_history[2:4]] == [
        "call-read-1",
        "call-list-1",
    ]


def test_tool_failure_is_returned_to_model(
    initial_messages, authorized_roots, tmp_path
):
    model = RecordingModel(
        [
            tool_response(
                "tool-failure-1",
                [
                    (
                        "call-missing-1",
                        "read_file",
                        {"path": str(tmp_path / "missing.txt")},
                    )
                ],
            ),
            text_response("text-4", "I will try another file."),
        ]
    )

    result = run_agent(
        model,
        initial_messages,
        authorized_roots,
        max_turns=2,
    )

    assert result["kind"] == "text"
    error_result = json.loads(model.calls[1][-1]["content"])
    assert not error_result["ok"]
    assert error_result["error"]["code"] == "not_found"


def test_max_turns_preserves_last_response(
    initial_messages, authorized_roots, tmp_path
):
    repeated_response = tool_response(
        "repeat-tool",
        [
            (
                "call-repeat-1",
                "read_file",
                {"path": str(tmp_path / "note.txt")},
            )
        ],
    )
    model = RecordingModel([repeated_response, repeated_response])

    result = run_agent(
        model,
        initial_messages,
        authorized_roots,
        max_turns=2,
    )

    assert len(model.calls) == 2
    assert result["kind"] == "budget_exhausted"
    assert result["response"]["id"] == "repeat-tool"


def test_invalid_tool_arguments_are_not_silently_accepted(
    initial_messages, authorized_roots
):
    response = tool_response(
        "invalid-arguments-1",
        [("call-invalid-1", "read_file", {"path": "placeholder"})],
    )
    response["choices"][0]["message"]["tool_calls"][0]["function"][
        "arguments"
    ] = '{"path": '
    model = RecordingModel([response, text_response("text-5", "Invalid input.")])

    result = run_agent(
        model,
        initial_messages,
        authorized_roots,
        max_turns=2,
    )

    assert result["kind"] == "text"
    error_result = json.loads(model.calls[1][-1]["content"])
    assert not error_result["ok"]
    assert error_result["error"]["code"] == "invalid_arguments"


def test_test_failure_is_returned_to_model(
    initial_messages, authorized_roots, monkeypatch
):
    import main

    def fake_test_runner(project_root, config):
        assert project_root.endswith("practice")
        assert config["test_file"] == "test_calculator.py"
        return {
            "exit_code": 1,
            "stdout": "AssertionError: expected 4, got 5",
            "stderr": "",
        }

    monkeypatch.setattr(main, "run_configured_tests", fake_test_runner)
    model = RecordingModel(
        [
            tool_response("tool-1", [("call-test-1", "run_tests", {})]),
            text_response("text-2", "The test failed."),
        ]
    )

    run_agent(model, initial_messages, authorized_roots, max_turns=2)

    tool_message = model.calls[1][2]
    assert tool_message["tool_call_id"] == "call-test-1"
    assert (
        json.loads(tool_message["content"])["stdout"]
        == "AssertionError: expected 4, got 5"
    )


def test_real_test_failure_is_returned_to_model(
    initial_messages, tmp_path, authorized_roots
):

    calculator = tmp_path / "learning_calculator.py"
    calculator.write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")

    (tmp_path / "test_learning_calculator.py").write_text(
        "from learning_calculator import add\n\n"
        "def test_add():\n    assert add(2, 3) == 5\n",
        encoding="utf-8",
    )

    model = RecordingModel(
        [
            tool_response("tool-real", [("call-real-test", "run_tests", {})]),
            text_response("text-real", "The test failed."),
        ]
    )

    run_agent(
        model,
        initial_messages,
        authorized_roots,
        max_turns=2,
        project_root=tmp_path,
        config={"test_file": "test_learning_calculator.py"},
    )

    tool_message = model.calls[1][2]
    result = json.loads(tool_message["content"])
    assert tool_message["tool_call_id"] == "call-real-test"
    assert result["exit_code"] == 1
    assert "test_add" in result["stdout"]
    assert "AssertionError" in result["stdout"]


def test_agent_repairs_code_after_test_failure(initial_messages, tmp_path):
    # pytest supplies initial_messages (our fixture) and tmp_path (a temporary directory).
    # Prepare a broken function and a test that expects the correct result.
    calculator = tmp_path / "learning_calculator.py"
    calculator.write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")

    (tmp_path / "test_learning_calculator.py").write_text(
        "from learning_calculator import add\n\n"
        "def test_add():\n    assert add(2, 3) == 5\n",
        encoding="utf-8",
    )

    # Script four model responses: test, edit, test again, then finish.
    model = RecordingModel(
        [
            tool_response("first-test", [("test-before", "run_tests", {})]),
            tool_response(
                "repair",
                [
                    (
                        "edit",
                        "edit_file",
                        {
                            "path": str(calculator),
                            "old_text": "return a - b",
                            "new_text": "return a + b",
                        },
                    )
                ],
            ),
            tool_response("second-test", [("test-after", "run_tests", {})]),
            text_response("done", "The repair is complete."),
        ]
    )

    # Let the agent edit and test only the temporary practice project.
    result = run_agent(
        model=model,
        messages=initial_messages,
        authorized_roots=[str(tmp_path)],
        max_turns=4,
        project_root=tmp_path,
        config={"test_file": "test_learning_calculator.py"},
    )

    # Read the three tool results from the conversation history, in order.
    tool_results = [
        json.loads(message["content"])
        for message in initial_messages
        if message["role"] == "tool"
    ]
    # The first test fails, the edit succeeds, and the second test passes.
    assert tool_results[0]["exit_code"] == 1
    assert tool_results[1]["ok"]
    assert tool_results[2]["exit_code"] == 0
    assert result["kind"] == "text"


def test_agent_reports_rejected_edit_outside_authorized_root(
    initial_messages, tmp_path
):
    # The agent may edit only the practice directory, not the file beside it.
    practice = tmp_path / "practice"
    practice.mkdir()
    outside_file = tmp_path / "outside.txt"
    outside_file.write_text("original", encoding="utf-8")

    model = RecordingModel(
        [
            tool_response(
                "unauthorized-edit",
                [
                    (
                        "edit-outside",
                        "edit_file",
                        {
                            "path": str(outside_file),
                            "old_text": "original",
                            "new_text": "changed",
                        },
                    )
                ],
            ),
            text_response("done", "The edit was rejected."),
        ]
    )

    run_agent(model, initial_messages, [str(practice)], max_turns=2)

    # The next model call sees the rejection, and the file stays unchanged.
    tool_message = model.calls[1][-1]
    tool_result = json.loads(tool_message["content"])
    assert tool_message["tool_call_id"] == "edit-outside"
    assert tool_result["error"]["code"] == "unauthorized"
    assert outside_file.read_text(encoding="utf-8") == "original"
