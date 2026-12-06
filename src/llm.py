
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)


def chat(messages, tools=None):
    try:
        request_params = {
            "model": "deepseek-flash",
            "messages": messages
        }

        if tools is not None:
            request_params["tools"] = tools

        response = client.chat.completions.create(**request_params)
        message = response.choices[0].message
        return message

    except Exception as e:
        print(f"模型调用失败：{e}")
        return None