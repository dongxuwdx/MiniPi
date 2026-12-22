def read_file(path: str) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as file:
            content = file.read()
    except Exception as e:
        return {"success": False, "error": str(e), "path": path}

    return {"success": True, "content": content, "path": path}


def call_model(messages: list[dict]) -> dict:
    last_message = messages[-1]
    role = last_message["role"]

    if role == "user":
        return {
            "type": "tool_call",
            "name": "read_file",
            "arguments": {"path": "calculator.py"},
        }
    elif role == "tool":
        content = last_message["content"]
        return {"type": "text", "content": content}


def agent_loop(
    user_input: str,
    max_turns: int = 10,
) -> dict:
    messages = [{"role": "user", "content": user_input}]

    for step in range(max_turns):
        response = call_model(messages)

        if response["type"] == "tool_call":
            messages.append(
                {
                    "role": "assistant",
                    "tool_calls": [response],
                }
            )

            res = read_file(response["arguments"]["path"])

            if not res["success"]:
                return {
                    "success": False,
                    "error": res["error"],
                    "steps": step + 1,
                }

            messages.append(
                {
                    "role": "tool",
                    "content": res["content"],
                }
            )

        elif response["type"] == "text":
            messages.append(
                {
                    "role": "assistant",
                    "content": response["content"],
                }
            )

            return {
                "success": True,
                "content": response["content"],
                "steps": step + 1,
            }

    return {
        "success": False,
        "error": "Maximum turns reached.",
        "steps": max_turns,
    }
