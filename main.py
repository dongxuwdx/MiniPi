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

from dataclasses import dataclass
import json
import os
import shutil
import tempfile
import time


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


def dispatch_tool(name, arguments, authorized_roots, project_root, config):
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
    elif name == "run_tests":
        return run_configured_tests(project_root, config)
    else:
        return {
            "ok": False,
            "error": {
                "code": "unknown_tool",
                "message": "The requested tool is not available.",
            },
        }


def run_agent(
    model,
    messages,
    authorized_roots,
    max_turns,
    project_root=None,
    config=None,
    session_path=None,
    max_messages=None,
):
    """
    run_agent takes a model, a list of messages, a list of authorized roots, and a maximum number of turns.
    It returns the final response from the model after executing any tool calls.
    """

    if max_messages is None:
        max_messages = 10

    steps = 0
    total_tokens = 0

    for _ in range(max_turns):

        context_result = select_context(messages, max_messages=max_messages)
        if not context_result["ok"]:
            return {
                "kind": "error",
                "error": context_result["error"],
            }

        context_messages = context_result["messages"]

        raw_response = model.complete(context_messages)

        steps += 1
        total_tokens += raw_response.get("usage", {}).get("total_tokens", 0)

        result = parse_response(raw_response)
        result["steps"] = steps
        result["total_tokens"] = total_tokens

        if result["kind"] == "text":
            messages.append({"role": "assistant", "content": result["content"]})
            save_result = save_messages(session_path, messages)
            if not save_result.get("ok"):
                return {
                    "kind": "error",
                    "error": {
                        "code": "save_error",
                        "message": f"Failed to save messages: {save_result.get('error', {}).get('message', 'Unknown error')}",
                    },
                    "response": raw_response,
                    "steps": steps,
                    "total_tokens": total_tokens,
                }
            return result

        elif result["kind"] == "tool_calls":
            tool_calls = result.get("tool_calls", [])
            assistant_message = raw_response["choices"][0]["message"]
            messages.append(assistant_message)
            save_result = save_messages(session_path, messages)
            if not save_result.get("ok"):
                return {
                    "kind": "error",
                    "error": {
                        "code": "save_error",
                        "message": f"Failed to save messages: {save_result.get('error', {}).get('message', 'Unknown error')}",
                    },
                    "response": raw_response,
                    "steps": steps,
                    "total_tokens": total_tokens,
                }

            if project_root is None:
                project_root = os.path.join(
                    os.path.dirname(os.path.abspath(__file__)), "practice"
                )
            if config is None:
                config = {"test_file": "test_calculator.py"}

            for call in tool_calls:
                try:
                    tool_name = call.get("function", {}).get("name")
                    tool_arguments = json.loads(
                        call.get("function", {}).get("arguments", "{}")
                    )
                    tool_result = dispatch_tool(
                        tool_name,
                        tool_arguments,
                        authorized_roots,
                        project_root,
                        config,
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
                save_result = save_messages(session_path, messages)
                if not save_result.get("ok"):
                    return {
                        "kind": "error",
                        "error": {
                            "code": "save_error",
                            "message": f"Failed to save messages: {save_result.get('error', {}).get('message', 'Unknown error')}",
                        },
                        "response": raw_response,
                        "steps": steps,
                        "total_tokens": total_tokens,
                    }

        elif result["kind"] == "error":
            return result

    return {
        "kind": "budget_exhausted",
        "response": raw_response,
        "steps": steps,
        "total_tokens": total_tokens,
    }


def run_configured_tests(project_root, config):
    """Run a configured pytest file in a fresh Python process."""
    import subprocess
    import sys

    try:
        result = subprocess.run(
            [sys.executable, "-B", "-m", "pytest", config["test_file"]],
            cwd=project_root,
            capture_output=True,
            text=True,
        )
        return {
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        }
    except Exception as e:
        return {
            "exit_code": 1,
            "error": {
                "code": "test_execution_error",
                "message": f"An error occurred while running tests: {str(e)}",
            },
        }


def save_messages(path, messages):
    """Save messages to a JSON file."""

    if path is None:
        path = "messages.json"

    temp_path = None

    try:
        directory = os.path.dirname(os.path.abspath(path))

        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=directory, delete=False
        ) as temp_file:
            temp_path = temp_file.name
            json.dump(messages, temp_file, indent=4)

        os.replace(temp_path, path)

        return {"ok": True, "path": path}

    except Exception as e:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "write_error",
                "message": f"An error occurred while saving messages: {str(e)}",
            },
        }

    finally:
        # Remove the temporary file if it still exists after a failure.
        if temp_path is not None and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass


def load_messages(path):
    """Load messages from a JSON file."""
    try:
        with open(path, "r", encoding="utf-8") as file:
            messages = json.load(file)
            return {"ok": True, "path": path, "messages": messages}
    except FileNotFoundError:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "not_found",
                "message": "The requested file was not found.",
            },
        }
    except json.JSONDecodeError:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "invalid_json",
                "message": "The file contains invalid JSON.",
            },
        }
    except Exception as e:
        return {
            "ok": False,
            "path": path,
            "error": {
                "code": "read_error",
                "message": f"An error occurred while loading messages: {str(e)}",
            },
        }


def resume_session(
    session_path,
    model,
    authorized_roots,
    max_turns,
    project_root=None,
    config=None,
):
    load_result = load_messages(session_path)
    if not load_result["ok"]:
        return {
            "kind": "error",
            "error": load_result["error"],
        }

    messages = load_result["messages"]

    pending_tool_calls = find_pending_tool_calls(messages)

    for pending_tool_call in pending_tool_calls:
        tool_call_name = pending_tool_call.get("function", {}).get("name")
        tool_call = pending_tool_call

        if tool_call_name == "read_file":
            try:
                arguments = json.loads(tool_call["function"]["arguments"])
            except json.JSONDecodeError:
                return {
                    "kind": "needs_recovery",
                    "messages": messages,
                    "pending_tool_calls": find_pending_tool_calls(messages),
                    "error": {
                        "code": "invalid_arguments",
                        "message": "Invalid JSON arguments.",
                    },
                }
            tool_result = dispatch_tool(
                tool_call_name,
                arguments,
                authorized_roots,
                project_root,
                config,
            )
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "content": json.dumps(tool_result),
                }
            )

            save_result = save_messages(session_path, messages)

            if not save_result["ok"]:
                return {
                    "kind": "error",
                    "error": save_result["error"],
                }
        elif tool_call_name == "edit_file":
            recover_result = recover_edit_file(tool_call, authorized_roots)
            if not recover_result["ok"]:
                return {
                    "kind": "needs_recovery",
                    "messages": messages,
                    "pending_tool_calls": find_pending_tool_calls(messages),
                    "error": recover_result.get("error"),
                }

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "content": json.dumps(recover_result),
                }
            )
            save_result = save_messages(session_path, messages)
            if not save_result["ok"]:
                return {"kind": "error", "error": save_result["error"]}
        else:
            return {
                "kind": "needs_recovery",
                "messages": messages,
                "pending_tool_calls": find_pending_tool_calls(messages),
            }

    if messages:
        last_message = messages[-1]

        if (
            last_message.get("role") == "assistant"
            and isinstance(last_message.get("content"), str)
            and not last_message.get("tool_calls")
        ):
            return {
                "kind": "completed",
                "messages": messages,
            }

    return run_agent(
        model=model,
        messages=messages,
        authorized_roots=authorized_roots,
        max_turns=max_turns,
        project_root=project_root,
        config=config,
        session_path=session_path,
    )


def find_pending_tool_calls(messages):

    tool_calls = []
    completed_call_ids = set()

    for message in messages:
        if message.get("role") == "assistant":
            tool_calls.extend(message.get("tool_calls") or [])
        elif message.get("role") == "tool":
            completed_call_ids.add(message.get("tool_call_id"))

    return [call for call in tool_calls if call.get("id") not in completed_call_ids]


def recover_edit_file(tool_call, authorized_roots):
    try:
        arguments_json = tool_call["function"]["arguments"]
        arguments = json.loads(arguments_json)
        path = arguments["path"]
        old_text = arguments["old_text"]
        new_text = arguments["new_text"]
    except (KeyError, TypeError, json.JSONDecodeError):
        return {
            "ok": False,
            "error": {
                "code": "invalid_arguments",
                "message": "Invalid edit arguments.",
            },
        }

    read_result = read_file(path, authorized_roots)

    if not read_result["ok"]:
        return read_result

    content = read_result["content"]

    if content.count(old_text) == 1 and new_text not in content:
        return edit_file(path, old_text, new_text, authorized_roots)
    else:
        return {
            "ok": False,
            "error": {
                "code": "needs_review",
                "message": "Cannot safely determine whether to retry the edit.",
            },
        }


def select_context(messages, max_messages):
    """Select a simple message window without modifying the original history."""

    # 1. Find system messages and the first user message.
    group_result = group_messages(messages)

    if not group_result["ok"]:
        return group_result

    groups = group_result["groups"]

    protected_group_indices = set()
    first_user_found = False

    for group_index, group in enumerate(groups):
        for message in group:
            role = message.get("role")

            if role == "system":
                protected_group_indices.add(group_index)

            elif role == "user" and not first_user_found:
                protected_group_indices.add(group_index)
                first_user_found = True

    protected_count = sum(len(groups[index]) for index in protected_group_indices)
    # 2. Check whether the protected messages fit.
    if protected_count > max_messages:
        return {
            "ok": False,
            "error": {
                "code": "budget_exceeded",
                "message": "Protected messages exceed the message budget.",
            },
        }

    # 3. Fill the remaining slots from newest to oldest.
    selected_group_indices = set(protected_group_indices)
    selected_count = protected_count

    for index in range(len(groups) - 1, -1, -1):
        if index in selected_group_indices:
            continue

        group_size = len(groups[index])

        if selected_count + group_size <= max_messages:
            selected_group_indices.add(index)
            selected_count += group_size

    # 4. Put selected messages back in their original order.
    selected_messages = []
    max_file_chars = 1000

    for index in sorted(selected_group_indices):
        group = groups[index]
        first_message = group[0]

        # Find the IDs of read_file calls in this group.
        read_call_ids = set()

        for call in first_message.get("tool_calls") or []:
            if call.get("function", {}).get("name") == "read_file":
                read_call_ids.add(call["id"])

        for message in group:
            if (
                message.get("role") == "tool"
                and message.get("tool_call_id") in read_call_ids
            ):
                tool_result = json.loads(message["content"])

                if (
                    tool_result.get("ok")
                    and len(tool_result["content"]) > max_file_chars
                ):
                    # Change a copy for the model; keep the original history intact.
                    tool_result["content"] = tool_result["content"][:max_file_chars]
                    tool_result["truncated"] = True

                    message = {
                        **message,
                        "content": json.dumps(tool_result),
                    }

            selected_messages.append(message)

    return {
        "ok": True,
        "messages": selected_messages,
    }


def group_messages(messages):

    groups = []
    index = 0

    while index < len(messages):
        message = messages[index]
        tool_calls = message.get("tool_calls") or []

        if message.get("role") == "assistant" and tool_calls:
            group = [message]
            call_ids = {call["id"] for call in tool_calls}
            match_ids = set()

            index += 1

            while index < len(messages):
                tool_message = messages[index]

                if tool_message.get("role") != "tool":
                    break

                call_id = tool_message.get("tool_call_id")

                if call_id not in call_ids or call_id in match_ids:
                    break

                group.append(tool_message)
                match_ids.add(call_id)
                index += 1

            if match_ids != call_ids:
                return {
                    "ok": False,
                    "error": {
                        "code": "incomplete_tool_group",
                        "message": "A tool call is missing a matching result.",
                    },
                }

            groups.append(group)

        else:
            if message.get("role") == "tool":
                return {
                    "ok": False,
                    "error": {
                        "code": "unexpected_tool_result",
                        "message": "A tool result has no matching request.",
                    },
                }

            groups.append([message])
            index += 1

    return {
        "ok": True,
        "groups": groups,
    }


def evaluate_add(add_function, cases):
    results = []
    passed = True
    for case in cases:
        a = case["a"]
        b = case["b"]
        expected = case["expected"]
        error = None

        try:
            actual = add_function(a, b)
        except Exception as e:
            error = str(e)
            passed = False
            actual = None

        case_passed = error is None and actual == expected

        if not case_passed:
            passed = False

        results.append(
            {
                "input": [a, b],
                "expected": expected,
                "actual": actual,
                "passed": case_passed,
                "error": error,
            }
        )

    return {
        "passed": passed,
        "results": results,
    }


@dataclass
class EvaluationResult:
    task_id: str
    success: bool
    duration_seconds: float
    steps: int
    total_tokens: int
    cost_usd: float


@dataclass
class EvaluationSummary:
    results: list[EvaluationResult]
    success_rate: float
    average_duration_seconds: float
    average_steps: float
    average_tokens: float
    total_cost_usd: float


def is_successful(agent_result: dict, tests_passed: bool):
    return agent_result["kind"] != "error" and tests_passed


def prepare_workspace(fixture_path: str, workspace_path: str):
    shutil.copytree(fixture_path, workspace_path)


def summarize_evaluations(
    results: list[EvaluationResult],
):
    if not results:
        raise ValueError("At least one evaluation result is required")

    successful_count = 0
    total_duration = 0.0
    total_steps = 0
    total_tokens = 0
    total_cost = 0.0

    for result in results:
        if result.success:
            successful_count += 1
        total_duration += result.duration_seconds
        total_steps += result.steps
        total_tokens += result.total_tokens
        total_cost += result.cost_usd

    count = len(results)

    return EvaluationSummary(
        results=results,
        success_rate=successful_count / count,
        average_duration_seconds=total_duration / count,
        average_steps=total_steps / count,
        average_tokens=total_tokens / count,
        total_cost_usd=total_cost,
    )


@dataclass
class EvaluationTask:
    task_id: str
    fixture_path: str
    test_file: str
    initial_messages: list[dict]
    target_file: str


def evaluate_task(
    task: EvaluationTask,
    model,
    cost_per_token: float = 0.0,
    max_turns: int = 10,
) -> EvaluationResult:

    if not os.path.isdir(task.fixture_path):
        raise FileNotFoundError(task.fixture_path)

    with tempfile.TemporaryDirectory() as temporary_root:
        workspace_path = os.path.join(temporary_root, "workspace")
        prepare_workspace(task.fixture_path, workspace_path)

        started_at = time.perf_counter()
        agent_messages = list(task.initial_messages)
        agent_messages.append(
            {
                "role": "user",
                "content": (
                    f"Target file: {os.path.join(workspace_path, task.target_file)}"
                ),
            }
        )
        agent_result = run_agent(
            model=model,
            messages=agent_messages,
            authorized_roots=[workspace_path],
            max_turns=max_turns,
            project_root=workspace_path,
            config={"test_file": task.test_file},
            session_path=os.path.join(workspace_path, "messages.json"),
        )

        test_result = run_configured_tests(
            workspace_path, {"test_file": task.test_file}
        )

        duration_seconds = time.perf_counter() - started_at

    tests_passed = test_result["exit_code"] == 0
    success = is_successful(agent_result, tests_passed)

    return EvaluationResult(
        task_id=task.task_id,
        success=success,
        duration_seconds=duration_seconds,
        steps=agent_result.get("steps", 0),
        total_tokens=agent_result.get("total_tokens", 0),
        cost_usd=agent_result.get("total_tokens", 0) * cost_per_token,
    )


def evaluate_tasks(
    tasks: list[EvaluationTask],
    model,
    cost_per_token: float = 0.0,
    max_turns: int = 10,
) -> EvaluationSummary:

    results = []

    for task in tasks:
        result = evaluate_task(
            task,
            model,
            cost_per_token=cost_per_token,
            max_turns=max_turns,
        )
        results.append(result)

    return summarize_evaluations(results)


@dataclass
class EvaluationSuite:
    development_tasks: list[EvaluationTask]
    holdout_tasks: list[EvaluationTask]


def evaluate_suite(
    suite: EvaluationSuite,
    model,
    cost_per_token: float = 0.0,
    max_turns: int = 10,
) -> dict[str, EvaluationSummary]:

    if not suite.development_tasks:
        raise ValueError("Development task set cannot be empty")

    if not suite.holdout_tasks:
        raise ValueError("Holdout task set cannot be empty")

    development_summary = evaluate_tasks(
        suite.development_tasks,
        model,
        cost_per_token=cost_per_token,
        max_turns=max_turns,
    )

    holdout_summary = evaluate_tasks(
        suite.holdout_tasks,
        model,
        cost_per_token=cost_per_token,
        max_turns=max_turns,
    )

    return {
        "development": development_summary,
        "holdout": holdout_summary,
    }


@dataclass
class ExperimentCondition:
    name: str
    max_turns: int


@dataclass
class ExperimentResult:
    condition: ExperimentCondition
    development: EvaluationSummary
    holdout: EvaluationSummary


def run_experiment(
    condition: ExperimentCondition,
    suite: EvaluationSuite,
    model,
    cost_per_token: float = 0.0,
) -> ExperimentResult:

    summaries = evaluate_suite(
        suite,
        model,
        cost_per_token=cost_per_token,
        max_turns=condition.max_turns,
    )

    return ExperimentResult(
        condition=condition,
        development=summaries["development"],
        holdout=summaries["holdout"],
    )


def run_experiments(
    conditions: list[ExperimentCondition],
    suite: EvaluationSuite,
    model_factory,
    cost_per_token: float = 0.0,
) -> list[ExperimentResult]:
    names = set()
    for condition in conditions:
        if condition.max_turns <= 0:
            raise ValueError("Experiment max_turns must be greater than zero")
        if condition.name in names:
            raise ValueError("Experiment condition names must be unique")
        names.add(condition.name)

    results = []

    for condition in conditions:
        model = model_factory()
        result = run_experiment(
            condition,
            suite,
            model,
            cost_per_token=cost_per_token,
        )
        results.append(result)

    return results


def compare_experiments(
    results: list[ExperimentResult],
) -> list[dict]:

    rows = []

    for result in results:
        rows.append(
            {
                "condition": result.condition.name,
                "max_turns": result.condition.max_turns,
                "development_success_rate": result.development.success_rate,
                "holdout_success_rate": result.holdout.success_rate,
                "average_steps": result.holdout.average_steps,
                "average_tokens": result.holdout.average_tokens,
                "average_duration_seconds": result.holdout.average_duration_seconds,
                "total_cost_usd": result.holdout.total_cost_usd,
            }
        )

    return rows

def save_experiments(
    results: list[ExperimentResult],
    path: str,
) -> None:

    rows = compare_experiments(results)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(rows, file, indent=2)
