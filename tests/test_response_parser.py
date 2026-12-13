from main import parse_response


def test_parse_text_response_preserves_content_and_finish_reason():
    response = {
        "choices": [
            {
                "message": {"role": "assistant", "content": "MiniPi"},
                "finish_reason": "stop",
            }
        ]
    }

    result = parse_response(response)

    assert result["kind"] == "text"
    assert result["content"] == "MiniPi"
    assert result["finish_reason"] == "stop"
    assert result["response"] is response


def test_parse_tool_call_response_preserves_tool_call():
    tool_call = {
        "id": "call-1",
        "type": "function",
        "function": {
            "name": "read_file",
            "arguments": '{"path":"note.txt"}',
        },
    }
    response = {
        "choices": [
            {
                "message": {
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [tool_call],
                },
                "finish_reason": "tool_calls",
            }
        ]
    }

    result = parse_response(response)

    assert result["kind"] == "tool_calls"
    assert result["tool_calls"] == [tool_call]
    assert result["finish_reason"] == "tool_calls"


def test_parse_invalid_response_returns_error():
    result = parse_response({"id": "completion-invalid"})

    assert result["kind"] == "error"
    assert result["error"]["code"] == "invalid_response"


def test_parse_model_error_preserves_error_code():
    response = {
        "error": {
            "code": "rate_limited",
            "message": "Try again later.",
        }
    }

    result = parse_response(response)

    assert result["kind"] == "error"
    assert result["error"]["code"] == "rate_limited"
    assert result["error"]["message"] == "Try again later."
