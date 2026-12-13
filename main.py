# import json
# import os
# from urllib.request import urlopen, Request
# from dotenv import load_dotenv
# from urllib.error import HTTPError

# load_dotenv()
# api_key = os.environ.get("DEEPSEEK_API_KEY")

# url = "https://api.deepseek.com/chat/completions"
# body = {
#     "model": "deepseek-flash",
#     "messages": [
#         {"role": "system", "content": "You are a helpful assistant."},
#         {"role": "user", "content": "Please only reply with MiniPi"},
#     ],
#     "thinking": {"type": "enabled"},
#     "reasoning_effort": "low",
#     "stream": False,
#     "max_tokens": 100,
# }

# request = Request(
#     url,
#     data=json.dumps(body).encode("utf-8"),
#     headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
# )

# try:
#     with urlopen(request, timeout=10) as response:
#         raw_response = response.read().decode("utf-8")
# except HTTPError as error:
#     print("HTTP status:", error.code)
#     print(error.read().decode("utf-8"))

# print("Raw response:", raw_response)

# import os
# from dotenv import load_dotenv
# from openai import OpenAI

# load_dotenv()

# client = OpenAI(
#     api_key=os.environ.get("DEEPSEEK_API_KEY"),
#     base_url="https://api.deepseek.com",
#     timeout=10,
#     max_retries=0,
# )

# response = client.chat.completions.create(
#     model="deepseek-flash",
#     messages=[
#         {"role": "system", "content": "You are a helpful assistant."},
#         {"role": "user", "content": "Please only reply with MiniPi"},
#     ],
#     stream=False,
#     reasoning_effort="low",
#     extra_body={"thinking": {"type": "enabled"}},
#     max_tokens=100,
# )

# print(response.choices[0].message.content)

# Raw response: {"id":"8e9c48ab-e6bf-4d76-b685-5e1c96334756","object":"chat.completion","created":1797131522,"model":"deepseek-flash","choices":[{"index":0,"message":{"role":"assistant","content":"MiniPi","reasoning_content":"We need answer only \"MiniPi\". Need comply."},"logprobs":null,"finish_reason":"stop"}],"usage":{"prompt_tokens":42,"completion_tokens":14,"total_tokens":56,"prompt_tokens_details":{"cached_tokens":0},"completion_tokens_details":{"reasoning_tokens":11},"prompt_cache_hit_tokens":0,"prompt_cache_miss_tokens":42},"system_fingerprint":"bc19ba97cbe016479903222bb1578db6"}

from logging import root
import json
import os

text_response = {
    "id": "completion-text",
    "object": "chat.completion",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": "MiniPi",
            },
            "finish_reason": "stop",
        }
    ],
}

tool_response = {
    "id": "completion-tool",
    "object": "chat.completion",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": None,
                "reasoning_content": None,
                "tool_calls": [
                    {
                        "id": "call-1",
                        "type": "function",
                        "function": {
                            "name": "read_file",
                            "arguments": '{"path":"note.txt"}',
                        },
                    }
                ],
            },
            "finish_reason": "tool_calls",
        }
    ],
}

invalid_response = {
    "id": "completion-invalid",
    "object": "chat.completion",
}


def parse_response(response):
    """
    parse_response takes a response object and returns a dictionary with the following structure:
    {
        "kind": "text" | "tool_calls" | "error",
        "response": response,
        "content": str | None,
        "tool_calls": list | None,
        "finish_reason": str | None,
        "error": {
            "code": str,
            "message": str,
        } | None,
    }
    """
    if response.get("error"):
        return error_result(
            response,
            response["error"].get("code", "model_error"),
            response["error"].get(
                "message",
                "The model returned an error.",
            ),
        )

    try:
        content = response.get("choices", [])[0].get("message", {}).get("content")
        if content:
            # {
            #     "kind": "text",
            #     "response": original_response,
            #     "content": "MiniPi",
            #     "finish_reason": "stop",
            # }
            return {
                "kind": "text",
                "response": response,
                "content": content,
                "finish_reason": response.get("choices", [])[0].get("finish_reason"),
            }
        else:
            # {
            #     "kind": "tool_calls",
            #     "response": original_response,
            #     "tool_calls": [...],
            #     "finish_reason": "tool_calls",
            # }
            if content == None and response.get("choices", [])[0].get(
                "message", {}
            ).get("tool_calls"):
                return {
                    "kind": "tool_calls",
                    "response": response,
                    "tool_calls": response.get("choices", [])[0]
                    .get("message", {})
                    .get("tool_calls"),
                    "finish_reason": response.get("choices", [])[0].get(
                        "finish_reason"
                    ),
                }

        return error_result(
            response,
            "invalid_response",
            "The model response could not be understood.",
        )
    except (IndexError, AttributeError) as e:
        # {
        #     "kind": "error",
        #     "error": {
        #         "code": "invalid_response",
        #         "message": "Response is missing choices",
        #     },
        #     "response": original_response,
        # }
        return {
            "kind": "error",
            "error": {
                "code": "invalid_response",
                "message": "Response is missing choices",
            },
            "response": response,
        }


def error_result(response, code, message):
    return {
        "kind": "error",
        "response": response,
        "error": {
            "code": code,
            "message": message,
        },
    }


# for test_response in [
#     text_response,
#     tool_response,
#     invalid_response,
# ]:
#     result = parse_response(test_response)
#     print(result["kind"])
#     print(result)

responses = [
    text_response,
    tool_response,
    invalid_response,
]


class FakeModel:
    def __init__(self, responses):
        self.responses = responses
        self.index = 0

    def complete(self, messages):
        if self.index < len(self.responses):
            response = self.responses[self.index]
            self.index += 1
            return response
        else:
            return {
                "id": "completion-exhausted",
                "object": "chat.completion",
                "choices": [],
                "error": {
                    "code": "script_exhausted",
                    "message": "The fake model has no scripted response left.",
                },
            }


messages = [
    {
        "role": "user",
        "content": "Please only reply with MiniPi",
    }
]

# fake_model = FakeModel(responses)
# for _ in range(4):
#     raw_response = fake_model.complete(messages)
#     result = parse_response(raw_response)
#     print(result["kind"])
#     print(result)


def read_file(path, authorized_roots):
    """
    read_file takes a path and a list of authorized roots and returns the contents of the file at that path.
    If the path is not authorized, it raises a ValueError.
    """
    # Check if the path is authorized
    path = os.path.abspath(os.path.realpath(path))

    for root in authorized_roots:
        root = os.path.abspath(os.path.realpath(root))
        try:
            inside_root = os.path.commonpath([path, root]) == root
        except ValueError:
            inside_root = False

        if inside_root:
            break
    else:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "unauthorized",
                "message": "The requested path is not authorized.",
            },
        }

    if os.path.isdir(path):
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "is_directory",
                "message": "The path points to a directory.",
            },
        }

    if not os.path.isfile(path):
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "not_found",
                "message": "The requested file was not found.",
            },
        }

    try:
        with open(path, "r") as f:
            content = f.read()
            return {
                "ok": True,
                "path": path,
                "content": content,
            }
    except Exception as e:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "read_error",
                "message": "An error occurred while reading the file.",
            },
        }


authorized_roots = [
    "/Users/luke/Code/MiniPi/practice",
    "/Users/luke/Code/MiniPi/docs",
]

# print(
#     read_file(
#         "/Users/luke/Code/MiniPi/practice/note.txt",
#         authorized_roots,
#     )
# )

# print(
#     read_file(
#         "/Users/luke/Code/MiniPi/docs/roadmap.svg",
#         authorized_roots,
#     )
# )

# print(
#     read_file(
#         "/Users/luke/Code/MiniPi/main.py",
#         authorized_roots,
#     )
# )

# print(
#     read_file(
#         "/Users/luke/Code/MiniPi/practice-old/note.txt",
#         authorized_roots,
#     )
# )


def list_directory(path, authorized_roots):
    """
    list_directory takes a path and a list of authorized roots and returns the contents of the directory at that path.
    If the path is not authorized, it raises a ValueError.
    """
    # Check if the path is authorized
    path = os.path.abspath(os.path.realpath(path))

    for root in authorized_roots:
        root = os.path.abspath(os.path.realpath(root))
        try:
            inside_root = os.path.commonpath([path, root]) == root
        except ValueError:
            inside_root = False

        if inside_root:
            break
    else:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "unauthorized",
                "message": "The requested path is not authorized.",
            },
        }

    if not os.path.isdir(path):
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "not_directory",
                "message": "The requested path is not a directory.",
            },
        }

    try:
        contents = os.listdir(path)
        return {
            "ok": True,
            "path": path,
            "contents": contents,
        }
    except Exception as e:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "list_error",
                "message": "An error occurred while listing the directory.",
            },
        }


# print(
#     list_directory(
#         "/Users/luke/Code/MiniPi/practice",
#         authorized_roots,
#     )
# )

# print(
#     list_directory(
#         "/Users/luke/Code/MiniPi/docs",
#         authorized_roots,
#     )
# )

# print(
#     list_directory(
#         "/Users/luke/Code/MiniPi/main.py",
#         authorized_roots,
#     )
# )

# print(
#     list_directory(
#         "/Users/luke/Code/MiniPi/missing",
#         authorized_roots,
#     )
# )

# print(
#     list_directory(
#         "/Users/luke/Code/MiniPi/private",
#         authorized_roots,
#     )
# )


def search_content(path, query, authorized_roots):
    """
    search_content takes a path, a query, and a list of authorized roots and returns the contents of the file at that path that match the query.
    If the path is not authorized, it raises a ValueError.
    """
    # Check if the path is authorized
    path = os.path.abspath(os.path.realpath(path))

    for root in authorized_roots:
        root = os.path.abspath(os.path.realpath(root))
        try:
            inside_root = os.path.commonpath([path, root]) == root
        except ValueError:
            inside_root = False

        if inside_root:
            break
    else:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "unauthorized",
                "message": "The requested path is not authorized.",
            },
        }

    matches = []

    if os.path.isfile(path):
        search_one_file(path, query, matches)

    elif os.path.isdir(path):
        for root, _, files in os.walk(path):
            for name in files:
                search_one_file(os.path.join(root, name), query, matches)
    else:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "not_found",
                "message": "The requested file was not found.",
            },
        }

    return {
        "ok": True,
        "path": path,
        "matches": matches,
    }


def search_one_file(path, query, matches):
    try:
        with open(path, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                if query in line:
                    matches.append(
                        {
                            "path": path,
                            "line": line_number,
                            "text": line.strip(),
                        }
                    )

    except Exception as e:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "read_error",
                "message": "An error occurred while reading the file.",
            },
        }


# print(
#     search_content(
#         "/Users/luke/Code/MiniPi/practice/note.txt",
#         "test",
#         authorized_roots,
#     )
# )

# print(
#     search_content(
#         "/Users/luke/Code/MiniPi/practice/note.txt",
#         "missing",
#         authorized_roots,
#     )
# )

# print(
#     search_content(
#         "/Users/luke/Code/MiniPi/practice",
#         "test",
#         authorized_roots,
#     )
# )


def edit_file(path, old_text, new_text, authorized_roots):
    path = os.path.abspath(os.path.realpath(path))

    for root in authorized_roots:
        root = os.path.abspath(os.path.realpath(root))
        try:
            inside_root = os.path.commonpath([path, root]) == root
        except ValueError:
            inside_root = False

        if inside_root:
            break
    else:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "unauthorized",
                "message": "The requested path is not authorized.",
            },
        }

    if not os.path.isfile(path):

        if os.path.isdir(path):
            return {
                "ok": False,
                "path": path,
                "error": {
                    "code": "is_directory",
                    "message": "The path points to a directory.",
                },
            }

        if not os.path.exists(path):
            return {
                "ok": False,
                "path": path,
                "error": {
                    "code": "not_found",
                    "message": "The requested file was not found.",
                },
            }

    try:
        with open(path, "r", encoding="utf-8") as file:
            content = file.read()
    except Exception as e:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "read_error",
                "message": "An error occurred while reading the file.",
            },
        }

    match_count = content.count(old_text)

    if match_count == 0:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "not_found",
                "message": "The text to replace was not found.",
            },
        }

    if match_count > 1:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "ambiguous_match",
                "message": "Multiple matches found. Please refine your search.",
            },
        }

    updated_content = content.replace(old_text, new_text, 1)

    try:
        with open(path, "w", encoding="utf-8") as file:
            file.write(updated_content)

    except Exception as e:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "write_error",
                "message": "An error occurred while writing to the file.",
            },
        }

    return {
        "ok": True,
        "path": path,
        "replacements": match_count,
    }


def write_file(path, content, authorized_roots, overwrite=False):
    path = os.path.abspath(os.path.realpath(path))

    for root in authorized_roots:
        root = os.path.abspath(os.path.realpath(root))
        try:
            inside_root = os.path.commonpath([path, root]) == root
        except ValueError:
            inside_root = False

        if inside_root:
            break
    else:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "unauthorized",
                "message": "The requested path is not authorized.",
            },
        }

    if os.path.isdir(path):
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "is_directory",
                "message": "The path points to a directory.",
            },
        }

    if os.path.exists(path) and not overwrite:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "file_exists",
                "message": "The file already exists. Use overwrite=True to overwrite.",
            },
        }

    try:
        with open(path, "w", encoding="utf-8") as file:
            file.write(content)
    except Exception as e:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "write_error",
                "message": f"The file could not be written.",
            },
        }

    return {
        "ok": True,
        "path": path,
        "written_lines": len(content.splitlines()),
    }


# test_path = "/Users/luke/Code/MiniPi/practice/write_test.txt"

# print("write new file:")
# print(
#     write_file(
#         test_path,
#         "alpha\nbeta\n",
#         authorized_roots,
#     )
# )

# print("write existing file without overwrite:")
# print(
#     write_file(
#         test_path,
#         "new content\n",
#         authorized_roots,
#     )
# )

# print("read written file:")
# print(read_file(test_path, authorized_roots))

# print("search written file:")
# print(
#     search_content(
#         test_path,
#         "beta",
#         authorized_roots,
#     )
# )

# print("edit written file:")
# print(
#     edit_file(
#         test_path,
#         "alpha",
#         "ALPHA",
#         authorized_roots,
#     )
# )

# print("read edited file:")
# print(read_file(test_path, authorized_roots))

# print("overwrite written file:")
# print(
#     write_file(
#         test_path,
#         "replaced\n",
#         authorized_roots,
#         overwrite=True,
#     )
# )

# print("list practice directory:")
# print(
#     list_directory(
#         "/Users/luke/Code/MiniPi/practice",
#         authorized_roots,
#     )
# )


def dispatch_tool(name, arguments, authorized_roots):
    if not isinstance(arguments, dict):
        return {
            "ok": False,
            "error": {
                "code": "invalid_arguments",
                "message": "Tool arguments must be an object.",
            },
        }

    required_arguments = {
        "read_file": ["path"],
        "list_directory": ["path"],
        "search_content": ["path", "query"],
        "edit_file": ["path", "old_text", "new_text"],
        "write_file": ["path", "content"],
    }

    if name == "read_file":
        if not all(arg in arguments for arg in required_arguments["read_file"]):
            return {
                "ok": False,
                "error": {
                    "code": "missing_arguments",
                    "message": f"Missing required arguments for {name}.",
                },
            }
        return read_file(arguments.get("path"), authorized_roots)
    elif name == "list_directory":
        if not all(arg in arguments for arg in required_arguments["list_directory"]):
            return {
                "ok": False,
                "error": {
                    "code": "missing_arguments",
                    "message": f"Missing required arguments for {name}.",
                },
            }
        return list_directory(arguments.get("path"), authorized_roots)
    elif name == "search_content":
        if not all(arg in arguments for arg in required_arguments["search_content"]):
            return {
                "ok": False,
                "error": {
                    "code": "missing_arguments",
                    "message": f"Missing required arguments for {name}.",
                },
            }
        return search_content(
            arguments.get("path"), arguments.get("query"), authorized_roots
        )
    elif name == "edit_file":
        if not all(arg in arguments for arg in required_arguments["edit_file"]):
            return {
                "ok": False,
                "error": {
                    "code": "missing_arguments",
                    "message": f"Missing required arguments for {name}.",
                },
            }
        return edit_file(
            arguments.get("path"),
            arguments.get("old_text"),
            arguments.get("new_text"),
            authorized_roots,
        )
    elif name == "write_file":
        if not all(arg in arguments for arg in required_arguments["write_file"]):
            return {
                "ok": False,
                "error": {
                    "code": "missing_arguments",
                    "message": f"Missing required arguments for {name}.",
                },
            }
        return write_file(
            arguments.get("path"),
            arguments.get("content"),
            authorized_roots,
            overwrite=arguments.get("overwrite", False),
        )
    else:
        return {
            "ok": False,
            "error": {
                "code": "unknown_tool",
                "message": "The requested tool is not available.",
            },
        }


# print(
#     dispatch_tool(
#         "read_file",
#         {"path": "/Users/luke/Code/MiniPi/practice/note.txt"},
#         authorized_roots,
#     )
# )

# print(
#     dispatch_tool(
#         "unknown_tool",
#         {},
#         authorized_roots,
#     )
# )

# print(
#     dispatch_tool(
#         "read_file",
#         {},
#         authorized_roots,
#     )
# )

# print(
#     dispatch_tool(
#         "search_content",
#         {"path": "/Users/luke/Code/MiniPi/practice"},
#         authorized_roots,
#     )
# )

# print(
#     dispatch_tool(
#         "read_file",
#         None,
#         authorized_roots,
#     )
# )


def run_agent(model, messages, authorized_roots, max_turns):
    """
    run_agent takes a model, a list of messages, a list of authorized roots, and a maximum number of turns.
    It returns the final response from the model after executing any tool calls.
    """
    for turn in range(max_turns):
        raw_response = model.complete(messages)
        result = parse_response(raw_response)

        if result["kind"] == "text":
            return result

        elif result["kind"] == "tool_calls":
            tool_calls = result.get("tool_calls", [])

            assistant_message = raw_response["choices"][0]["message"]
            messages.append(assistant_message)

            for call in tool_calls:
                try:
                    tool_name = call.get("function", {}).get("name")
                    tool_arguments = json.loads(
                        call.get("function", {}).get("arguments", "{}")
                    )
                    tool_result = dispatch_tool(
                        tool_name, tool_arguments, authorized_roots
                    )
                except json.JSONDecodeError as e:
                    tool_result = {
                        "ok": False,
                        "error": {
                            "code": "invalid_arguments",
                            "message": f"Invalid JSON arguments: {str(e)}",
                        },
                    }

                except Exception as e:
                    tool_result = {
                        "ok": False,
                        "error": {
                            "code": "tool_execution_error",
                            "message": f"An error occurred while executing the tool: {str(e)}",
                        },
                    }

                messages.append(
                    {
                        "role": "tool",
                        "content": json.dumps(tool_result),
                        "tool_call_id": call.get("id"),
                    }
                )

        elif result["kind"] == "error":
            return result

    return {
        "kind": "error",
        "error": {
            "code": "max_turns_exceeded",
            "message": f"Maximum number of turns ({max_turns}) exceeded.",
        },
        "response": raw_response,
    }
