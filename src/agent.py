
import json

from src.tools import (
    load_csv,
    filter_data,
    get_missing_values,
    get_average,
    get_column_info,
    get_numeric_summary,
)


# ==============================
# 1. 会话状态管理
# ==============================

# 保存当前会话的对话历史
conversation_history = []

# 保存当前会话加载的数据
current_df = None


def reset_conversation():
    """重置当前会话的对话历史和数据。"""
    global conversation_history, current_df

    conversation_history = []
    current_df = None

    print("当前会话已重置。")


# ==============================
# 2. 工具注册表
# ==============================

TOOLS = {
    "load_csv": load_csv,
    "filter_data": filter_data,
    "get_missing_values": get_missing_values,
    "get_average": get_average,
    "get_column_info": get_column_info,
    "get_numeric_summary": get_numeric_summary,
}


# ==============================
# 3. 工具描述
# ==============================

TOOL_DESCRIPTIONS = {
    "load_csv": "读取 CSV 文件并返回 DataFrame",
    "filter_data": "根据指定列和值筛选数据",
    "get_missing_values": "统计每一列的缺失值数量",
    "get_average": "计算指定数值列的平均值",
    "get_column_info": "获取数据表的行数、列数和每列的数据类型",
    "get_numeric_summary": "统计所有数值列的基本情况，包括均值、标准差、最小值和最大值",
}


# ==============================
# 4. 工具参数定义
# ==============================

TOOL_PARAMETERS = {
    "get_missing_values": ["df"],
    "filter_data": ["df", "column", "operator", "value"],
    "load_csv": ["file_path"],
    "get_average": ["df", "column"],
    "get_column_info": ["df"],
    "get_numeric_summary": ["df"],
}

# ==============================
#
# ==============================
def get_tool_arguments(tool_name, arguments, df):
    """根据工具名称自动组装工具所需的参数。"""
    parameter_names = TOOL_PARAMETERS.get(tool_name)

    if parameter_names is None:
        raise ValueError(f"没有找到工具 {tool_name} 的参数配置")

    tool_args = []

    for name in parameter_names:
        if name == "df":
            tool_args.append(df)
        elif name == "file_path" and tool_name == "load_csv":
            tool_args.append(arguments.get(name))
        else:
            tool_args.append(arguments[name])

    return tool_args
# ==============================
# 5. Function Calling Schema
# ==============================

FUNCTION_SCHEMAS = [
    {
    "type": "function",
    "function": {
        "name": "filter_data",
        "description": "根据指定列、比较运算符和值筛选数据",
        "parameters": {
            "type": "object",
            "properties": {
                "column": {
                    "type": "string",
                    "description": "需要筛选的列名"
                },
                "operator": {
                    "type": "string",
                    "enum": ["==", ">", "<", ">=", "<="],
                    "description": "比较运算符，支持等于、大于、小于、大于等于、小于等于"
                },
                "value": {
                    "type": "string",
                    "description": "需要匹配的值"
                }
            },
            "required": ["column", "operator", "value"]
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
            "name": "get_average",
            "description": "计算指定数值列的平均值",
            "parameters": {
                "type": "object",
                "properties": {
                    "column": {
                        "type": "string",
                        "description": "需要计算平均值的列名"
                    }
                },
                "required": ["column"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_column_info",
            "description": "获取 CSV 数据的总行数、总列数和每一列的数据类型",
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
            "name": "get_numeric_summary",
            "description": "统计 CSV 中所有数值列的数量、均值、标准差、最小值和最大值等信息",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]


# ==============================
# 6. 工具执行函数
# ==============================

def run_tool(tool_name, *args):
    """根据工具名称执行对应的 Python 函数。"""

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


# ==============================
# 7. 处理模型的工具调用
# ==============================

def handle_tool_call(tool_call, df):
    """解析模型的工具调用请求，并执行对应工具。"""

    try:
        # 1. 获取模型返回的工具名称、参数和调用 ID
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        tool_call_id = tool_call.id

        print(f"[Agent] 模型请求调用工具：{tool_name}")

        # 2. 检查是否已经加载 CSV
        if tool_name != "load_csv" and df is None:
            print("请先加载 CSV 数据，再执行数据分析。")
            return None, df

        # 3. 自动组装参数并执行工具
        if tool_name not in TOOLS:
            print(f"不支持的工具：{tool_name}")
            return None, df

        tool_args = get_tool_arguments(tool_name, arguments, df)
        result = run_tool(tool_name, *tool_args)

        if tool_name == "load_csv":
            df = result

        # 4. 检查工具是否执行成功
        if result is None:
            return None, df

        print(f"[Agent] 工具执行成功：{tool_name}")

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


# ==============================
# 8. Agent 主循环
# ==============================

def run_agent(user_message):
    """运行 Agent，支持连续对话和工具调用。"""

    global conversation_history, current_df

    # 1. 保存用户消息
    conversation_history.append(
        {"role": "user", "content": user_message}
    )

    messages = conversation_history

    # 2. 获取当前会话的数据
    df = current_df
    max_iterations = 10

    for _ in range(max_iterations):
        from src.llm import chat

        message = chat(messages)

        if message is None:
            return "模型调用失败，请检查 API 配置或网络。"

        # 3. 如果模型不再请求工具，保存最终回答
        if not message.tool_calls:
            conversation_history.append(
                {"role": "assistant", "content": message.content}
            )
            return message.content

        # 4. 保存模型的工具调用请求
        messages.append(message.model_dump(exclude_none=True))

        # 5. 执行模型请求的工具
        for tool_call in message.tool_calls:
            tool_message, df = handle_tool_call(tool_call, df)

            if tool_message is None:
                return "工具执行失败，请检查工具参数或数据。"

            messages.append(tool_message)

        # 6. 保存最新的数据
        current_df = df

    return "Agent 已达到最大执行轮数，请重新尝试。"
