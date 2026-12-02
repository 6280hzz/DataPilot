import os
from dotenv import load_dotenv
from openai import OpenAI
from src.agent import FUNCTION_SCHEMAS

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)
def chat(messages):
    try:
        from src.agent import FUNCTION_SCHEMAS

        response = client.chat.completions.create(
            model="deepseek-flash",
            messages=messages,
            tools=FUNCTION_SCHEMAS
        )

        message = response.choices[0].message
        return message

    except Exception as e:
        print(f"模型调用失败：{e}")
        return None