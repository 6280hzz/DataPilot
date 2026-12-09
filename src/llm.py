
import os

from dotenv import load_dotenv
from openai import OpenAI

from src.observability import record_token_usage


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

        # 记录模型 Token 使用量
        usage = response.usage

        if usage is not None:
            record_token_usage(
                prompt_tokens=usage.prompt_tokens,
                completion_tokens=usage.completion_tokens,
                total_tokens=usage.total_tokens,
                model=request_params["model"]
            )

        message = response.choices[0].message

        return message

    except Exception as e:
        print(f"模型调用失败：{e}")
        return None
