
import os

from dotenv import load_dotenv

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI


# ==============================
# 1. 加载环境变量
# ==============================

load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")

if not api_key:
    raise ValueError("没有找到 DEEPSEEK_API_KEY，请检查 .env 文件")


# ==============================
# 2. 创建提示词模板
# ==============================

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "你是一个专业的数据分析助手，擅长使用 Pandas 进行数据分析。"
        "请使用中文回答，尽量清晰、准确。"
    ),
    (
        "human",
        "{question}"
    )
])


# ==============================
# 3. 创建 DeepSeek 模型
# ==============================

model = ChatOpenAI(
    model="deepseek-flash",
    api_key=api_key,
    base_url="https://api.deepseek.com",
    temperature=0
)


# ==============================
# 4. 创建输出解析器
# ==============================

parser = StrOutputParser()


# ==============================
# 5. 使用 LCEL 连接组件
# ==============================

chain = prompt | model | parser


# ==============================
# 6. 调用 Chain
# ==============================

questions = [
    "Pandas 如何处理缺失值？",
    "如何计算 DataFrame 的平均值？"
]

for question in questions:
    print("\n用户问题：", question)

    try:
        result = chain.invoke({
            "question": question
        })

        print("DeepSeek 回答：")
        print(result)

    except Exception as e:
        print(f"模型调用失败：{e}")

    print("-" * 50)
