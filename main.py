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

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.environ.get("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
    timeout=10,
    max_retries=0,
)

response = client.chat.completions.create(
    model="deepseek-flash",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Please only reply with MiniPi"},
    ],
    stream=False,
    reasoning_effort="low",
    extra_body={"thinking": {"type": "enabled"}},
    max_tokens=100,
)

print(response.choices[0].message.content)
