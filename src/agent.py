import json
from src.tools import (
    load_csv,
    filter_data,
    get_missing_values,
    get_average_salary,
    
)

TOOLS = {
    "load_csv": load_csv,
    "filter_data": filter_data,
    "get_missing_values": get_missing_values,
    "get_average_salary": get_average_salary,
}

TOOL_DESCRIPTIONS = {
    "load_csv": "读取 CSV 文件并返回 DataFrame",
    "filter_data": "根据指定列和值筛选数据",
    "get_missing_values": "统计每一列的缺失值数量",
    "get_average_salary": "计算平均工资",
}

TOOL_PARAMETERS = {
    "get_missing_values": ["df"],
    "filter_data": ["df", "column", "value"],
    "load_csv": ["file_path"],
    "get_average_salary": ["salaries"],
}

FUNCTION_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "filter_data",
            "description": "根据指定列和值筛选数据",
            "parameters": {
                "type": "object",
                "properties": {
                    "column": {
                        "type": "string",
                        "description": "需要筛选的列名"
                    },
                    "value": {
                        "type": "string",
                        "description": "需要匹配的值"
                    }
                },
                "required": ["column", "value"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_missing_values",
            "description": "统计每一列的缺失值数量",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "load_csv",
            "description": "读取 CSV 文件并返回 DataFrame",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "CSV 文件路径，可选"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_average_salary",
            "description": "计算平均工资",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]


def run_tool(tool_name, *args):
    if tool_name not in TOOLS:
        print(f"工具不存在：{tool_name}")
        return None

    tool = TOOLS[tool_name]

    try:
        result = tool(*args)
        return result
    except TypeError as e:
        print(f"工具参数错误：{e}")
        return None


def handle_tool_call(tool_call, df):
    try:
        # 1. 获取模型返回的工具名称、参数和调用 ID
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        tool_call_id = tool_call.id

        # 2. 检查是否已经加载 CSV
        if tool_name != "load_csv" and df is None:
            print("请先加载 CSV 数据，再执行数据分析。")
            return None, df

        # 3. 根据工具名称执行对应的 Python 函数
        if tool_name == "get_missing_values":
            result = run_tool(tool_name, df)

        elif tool_name == "filter_data":
            result = run_tool(
                tool_name,
                df,
                arguments["column"],
                arguments["value"]
            )

        elif tool_name == "get_average_salary":
            result = run_tool(tool_name, df["salary"])

        elif tool_name == "load_csv":
            result = run_tool(
                tool_name,
                arguments.get("file_path")
            )
            df = result

        else:
            print(f"不支持的工具：{tool_name}")
            return None, df

        # 4. 检查工具是否执行成功
        if result is None:
            return None, df

        # 5. 构造工具执行结果消息
        tool_message = {
            "role": "tool",
            "tool_call_id": tool_call_id,
            "content": str(result)
        }

        # 6. 返回工具消息和最新的 DataFrame
        return tool_message, df

    except KeyError as e:
        print(f"工具参数缺失：{e}")
        return None, df

def run_agent(user_message):
    # 1. 创建对话记录
    messages = [
        {"role": "user", "content": user_message}
    ]

    # 2. 初始化 DataFrame
    df = None
    max_iterations = 10

    for _ in range(max_iterations):
        from src.llm import chat

        message = chat(messages)

        if message is None:
            return "模型调用失败，请检查 API 配置或网络。"

        if not message.tool_calls:
            return message.content
        messages.append(message.model_dump(exclude_none=True))
        for tool_call in message.tool_calls:
            tool_message, df = handle_tool_call(tool_call, df)

            if tool_message is None:
                return "工具执行失败，请检查工具参数或数据。"

            messages.append(tool_message)
    return "Agent 已达到最大执行轮数，请重新尝试。"