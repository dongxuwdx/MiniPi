import json
import os
from urllib.request import urlopen, Request
from dotenv import load_dotenv
from urllib.error import HTTPError

load_dotenv()
api_key = os.environ.get("DEEPSEEK_API_KEY")

url = "https://api.deepseek.com/chat/completions"
body = {
    "model": "deepseek-flash",
    "messages": [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "[notes] MiniPi"},
    ],
    "thinking": {"type": "enabled"},
    "reasoning_effort": "low",
    "stream": False,
    "max_tokens": 100,
}

request = Request(
    url,
    data=json.dumps(body).encode("utf-8"),
    headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
)

try:
    with urlopen(request, timeout=10) as response:
        raw_response = response.read().decode("utf-8")
except HTTPError as error:
    print("HTTP status:", error.code)
    print(error.read().decode("utf-8"))

print("Raw response:", raw_response)
