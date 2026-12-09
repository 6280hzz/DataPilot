
from openai import OpenAI

from src.config import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_MODEL,
    DEEPSEEK_BASE_URL,
    validate_config,
)

from src.observability import record_token_usage


# ==============================
# 1. 初始化模型客户端
# ==============================

validate_config()

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url=DEEPSEEK_BASE_URL
)


# ==============================
# 2. 模型调用
# ==============================

def chat(messages, tools=None):
    try:
        request_params = {
            "model": DEEPSEEK_MODEL,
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
                model=DEEPSEEK_MODEL
            )

        message = response.choices[0].message

        return message

    except Exception as e:
        print(f"模型调用失败：{e}")
        return None
