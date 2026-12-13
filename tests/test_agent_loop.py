import json
import unittest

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


class AgentLoopTests(unittest.TestCase):
    authorized_roots = ["/Users/luke/Code/MiniPi/practice"]
    initial_messages = [{"role": "user", "content": "Inspect the practice files."}]

    def test_text_response_stops_immediately(self):
        model = RecordingModel([text_response("text-1", "Done.")])

        result = run_agent(
            model,
            self.initial_messages,
            self.authorized_roots,
            max_turns=3,
        )

        self.assertEqual(result["kind"], "text")
        self.assertEqual(result["content"], "Done.")
        self.assertEqual(len(model.calls), 1)

    def test_tool_result_history_contains_assistant_call_then_tool_result(self):
        model = RecordingModel(
            [
                tool_response(
                    "tool-1",
                    [
                        (
                            "call-read-1",
                            "read_file",
                            {"path": "/Users/luke/Code/MiniPi/practice/note.txt"},
                        )
                    ],
                ),
                text_response("text-2", "I read the file."),
            ]
        )

        result = run_agent(
            model,
            self.initial_messages,
            self.authorized_roots,
            max_turns=2,
        )

        self.assertEqual(result["kind"], "text")
        self.assertEqual(len(model.calls), 2)

        second_history = model.calls[1]
        self.assertEqual(second_history[1]["role"], "assistant")
        self.assertIn("tool_calls", second_history[1])
        self.assertEqual(second_history[2]["role"], "tool")
        self.assertEqual(second_history[2]["tool_call_id"], "call-read-1")

        tool_result = json.loads(second_history[2]["content"])
        self.assertTrue(tool_result["ok"])

    def test_multiple_tool_calls_keep_their_order(self):
        model = RecordingModel(
            [
                tool_response(
                    "tool-2",
                    [
                        (
                            "call-read-1",
                            "read_file",
                            {"path": "/Users/luke/Code/MiniPi/practice/note.txt"},
                        ),
                        (
                            "call-list-1",
                            "list_directory",
                            {"path": "/Users/luke/Code/MiniPi/practice"},
                        ),
                    ],
                ),
                text_response("text-3", "I inspected both."),
            ]
        )

        result = run_agent(
            model,
            self.initial_messages,
            self.authorized_roots,
            max_turns=2,
        )

        self.assertEqual(result["kind"], "text")
        second_history = model.calls[1]
        self.assertEqual(
            [message["tool_call_id"] for message in second_history[2:4]],
            ["call-read-1", "call-list-1"],
        )

    def test_tool_failure_is_returned_to_model(self):
        model = RecordingModel(
            [
                tool_response(
                    "tool-failure-1",
                    [
                        (
                            "call-missing-1",
                            "read_file",
                            {"path": "/Users/luke/Code/MiniPi/practice/missing.txt"},
                        )
                    ],
                ),
                text_response("text-4", "I will try another file."),
            ]
        )

        result = run_agent(
            model,
            self.initial_messages,
            self.authorized_roots,
            max_turns=2,
        )

        self.assertEqual(result["kind"], "text")
        error_result = json.loads(model.calls[1][-1]["content"])
        self.assertFalse(error_result["ok"])
        self.assertEqual(error_result["error"]["code"], "not_found")

    def test_max_turns_preserves_last_response(self):
        repeated_response = tool_response(
            "repeat-tool",
            [
                (
                    "call-repeat-1",
                    "read_file",
                    {"path": "/Users/luke/Code/MiniPi/practice/note.txt"},
                )
            ],
        )
        model = RecordingModel([repeated_response, repeated_response])

        result = run_agent(
            model,
            self.initial_messages,
            self.authorized_roots,
            max_turns=2,
        )

        self.assertEqual(len(model.calls), 2)
        self.assertEqual(result["kind"], "error")
        self.assertEqual(result["error"]["code"], "max_turns_exceeded")
        self.assertEqual(result["response"]["id"], "repeat-tool")

    def test_invalid_tool_arguments_are_not_silently_accepted(self):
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
            self.initial_messages,
            self.authorized_roots,
            max_turns=2,
        )

        self.assertEqual(result["kind"], "text")
        error_result = json.loads(model.calls[1][-1]["content"])
        self.assertFalse(error_result["ok"])
        self.assertEqual(error_result["error"]["code"], "invalid_arguments")


if __name__ == "__main__":
    unittest.main()
