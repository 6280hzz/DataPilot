
import json

from src.tools import (
    load_csv,
    filter_data,
    get_missing_values,
    get_average,
    get_column_info,
    get_numeric_summary,
    plot_bar_chart,
    plot_line_chart,
    plot_scatter_chart,
)


# ==============================
# 1. 会话状态管理
# ==============================

# 保存当前会话的对话历史
conversation_history = []
SYSTEM_PROMPT = """
你是一个专业的数据分析 Agent。

请严格遵循以下规则：
1. 必须准确理解用户提出的数据分析要求。
2. 用户提出筛选条件时，必须按照用户表达的比较关系选择运算符。
3. 大于对应 >，小于对应 <，等于对应 ==。
4. 大于等于对应 >=，小于等于对应 <=。
5. 不允许擅自修改用户指定的筛选条件。
6. 用户提出多个任务时，必须完成所有任务后才能给出最终回答。
7. 如果任务需要调用工具，必须调用正确的工具并检查执行结果。
"""


PLANNING_SYSTEM_PROMPT = """
你是一个专业的数据分析任务规划器。

你的职责是分析用户的任务，并将复杂任务拆解为有顺序的执行步骤。

可用工具及其参数：

1. load_csv
   参数:file_path

2. filter_data
   参数:df, column, operator, value

3. get_missing_values
   参数:df

4. get_average
   参数:df, column

5. get_column_info
   参数:df

6. get_numeric_summary
   参数:df
7. plot_bar_chart
   参数:df, x_column, y_column, output_path(可选)

8. plot_line_chart
   参数:df, x_column, y_column, output_path(可选)

9. plot_scatter_chart
   参数:df, x_column, y_column, output_path(可选)

参数规则：
1. 必须严格使用上面列出的参数名称。
2. 不允许将 file_path 改成 path。
3. 不允许将 df 改成 data。
4. 不允许将多个参数合并成 condition。
5. df 参数必须引用之前 load_csv 步骤的结果。
6. x_column 和 y_column 必须填写 DataFrame 中真实存在的列名。
7. output_path 是可选参数，不填写时使用工具默认保存路径。
8. 如果参数需要使用前面步骤的计算结果，
   使用 {"from_step": 步骤编号} 引用。

规划规则：
1. 根据用户需求拆解任务。
2. 明确每一步需要使用的工具。
3. 按照任务依赖关系安排执行顺序。
4. 不要使用不存在的工具。
5. 如果后续步骤依赖前面步骤的结果，必须明确说明依赖关系。
6. 只生成计划，不执行工具。
7. 每个步骤必须包含 arguments 字段，用于提供工具调用参数。
8. 如果某个参数需要使用前面步骤的执行结果，必须使用
   {"from_step": 步骤编号} 的格式引用。

请严格使用 JSON 格式返回：

{
    "goal": "用户任务目标",
    "steps": [
        {
            "step": 1,
            "tool": "工具名称",
            "description": "执行步骤",
            "arguments": {},
            "depends_on": []
        }
    ]
}
"""


# 保存当前会话加载的数据
current_df = None


def validate_plan(plan):
    """检查任务计划是否合法。"""

    # 1. 检查计划基本结构
    if not isinstance(plan, dict):
        return False, "计划必须是字典格式。"

    if not isinstance(plan.get("goal"), str) or not plan["goal"].strip():
        return False, "计划缺少有效的 goal。"

    steps = plan.get("steps")

    if not isinstance(steps, list) or not steps:
        return False, "计划缺少有效的 steps。"

    # 2. 检查步骤编号和工具名称
    step_numbers = set()

    for step in steps:
        if not isinstance(step, dict):
            return False, "步骤必须是字典格式。"
        description = step.get("description")

        if not isinstance(description, str) or not description.strip():
            return False, "步骤 description 必须是非空字符串"

        step_number = step.get("step")
        tool_name = step.get("tool")
        dependencies = step.get("depends_on")
        arguments = step.get("arguments")

        if not isinstance(arguments, dict):
            return False, f"步骤 {step_number} 的 arguments 必须是字典。"

        if not isinstance(step_number, int) or isinstance(step_number, bool):
            return False, "步骤编号必须是整数。"

        if step_number <= 0:
            return False, "步骤编号必须是大于 0 的正整数。"

        if step_number in step_numbers:
            return False, f"步骤编号重复：{step_number}"

        if tool_name not in TOOLS:
            return False, f"不存在的工具：{tool_name}"

        if not isinstance(dependencies, list):
            return False, f"步骤 {step_number} 的 depends_on 必须是列表。"

        if not all(
            isinstance(dependency, int) and not isinstance(dependency, bool)
            for dependency in dependencies
        ):
            return False, f"步骤 {step_number} 的依赖编号必须是整数。"

        if len(dependencies) != len(set(dependencies)):
            return False, f"步骤 {step_number} 存在重复依赖。"

        step_numbers.add(step_number)
            # 检查步骤是否按照编号递增排列
    for previous_step, current_step in zip(steps, steps[1:]):
        if current_step["step"] <= previous_step["step"]:
            return False, "步骤必须按照编号递增排列。"

    # 3. 检查步骤依赖关系
    for step in steps:
        step_number = step["step"]

        for dependency in step["depends_on"]:
            if dependency not in step_numbers:
                return False, (
                    f"步骤 {step_number} 依赖了不存在的步骤：{dependency}"
                )

            if dependency == step_number:
                return False, (
                    f"步骤 {step_number} 不能依赖自身。"
                )

            if dependency > step_number:
                return False, (
                    f"步骤 {step_number} 不能依赖后续步骤：{dependency}"
                )
                # 4. 检查参数引用的步骤是否声明为依赖
    for step in steps:
        step_number = step["step"]
        dependencies = step["depends_on"]
        arguments = step["arguments"]

        for name, value in arguments.items():

            if isinstance(value, dict) and set(value.keys()) == {"from_step"}:
                reference_step = value["from_step"]

                if not isinstance(reference_step, int) or isinstance(reference_step, bool):
                    return False, (
                        f"步骤 {step_number} 的参数 {name} "
                        "引用编号必须是整数。"
                    )

                if reference_step not in dependencies:
                    return False, (
                        f"步骤 {step_number} 引用了步骤 "
                        f"{reference_step}，但没有声明对应依赖。"
                    )

    return True, "计划校验通过。"


def plan_task(user_message):
    """分析用户任务，并生成执行计划。"""

    from src.llm import chat

    planning_messages = [
        {
            "role": "system",
            "content": PLANNING_SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": user_message
        }
    ]

    # 1. 请求模型生成计划
    message = chat(planning_messages)

    if message is None or not message.content:
        print("[Planning] 计划生成失败。")
        return None

    # 2. 将 JSON 文本转换为 Python 字典
    try:
        plan = json.loads(message.content)

    except json.JSONDecodeError as e:
        print(f"[Planning] JSON 解析失败：{e}")
        print(f"[Planning] 模型原始回答：{message.content}")
        return None

    # 3. 检查计划是否合法
    is_valid, error_message = validate_plan(plan)

    if not is_valid:
        print(f"[Planning] 计划校验失败：{error_message}")
        return None

    print("[Planning] 计划校验通过。")

    # 4. 输出并返回计划
    print("\n===== Agent 任务计划 =====")
    print(json.dumps(plan, ensure_ascii=False, indent=4))

    return plan


# ==============================
# Planning 执行器
# ==============================

def execute_plan(plan):
    """按照任务计划依次执行工具。"""

    # 1. 检查计划是否合法
    is_valid, error_message = validate_plan(plan)

    if not is_valid:
        print(f"[Executor] 计划校验失败：{error_message}")
        return None

    # 2. 保存每一步的执行结果
    step_results = {}

    print("\n===== 开始执行任务计划 =====")
        # 3. 按顺序遍历计划步骤
    for step in plan["steps"]:
        step_number = step["step"]
        tool_name = step["tool"]
        arguments = step["arguments"]

        print(f"\n[Executor] 正在执行第 {step_number} 步：{tool_name}")
        print(f"[Executor] {step['description']}")
                # 4. 解析参数中的步骤结果引用
        resolved_arguments = {}

        for name, value in arguments.items():

            if isinstance(value, dict) and set(value.keys()) == {"from_step"}:
                reference_step = value["from_step"]

                if reference_step not in step_results:
                    print(
                        f"[Executor] 错误：步骤 {step_number} "
                        f"引用了尚未执行的步骤 {reference_step}"
                    )
                    return None

                resolved_arguments[name] = step_results[reference_step]

            else:
                resolved_arguments[name] = value
                    # 5. 检查工具参数是否完整
        required_parameters = TOOL_PARAMETERS[tool_name]

        missing_parameters = [
            name for name in required_parameters
            if name not in resolved_arguments
        ]

        allowed_parameters = list(required_parameters)

        if tool_name in [
            "plot_bar_chart",
            "plot_line_chart",
            "plot_scatter_chart",
        ]:
            allowed_parameters.append("output_path")

        extra_parameters = [
            name for name in resolved_arguments
            if name not in allowed_parameters
        ]

        if missing_parameters:
            print(
                f"[Executor] 缺少工具参数：{missing_parameters}"
            )
            return None

        if extra_parameters:
            print(
                f"[Executor] 存在多余工具参数：{extra_parameters}"
            )
            return None
            # 6. 按照工具定义的顺序组装参数
        tool_args = [
            resolved_arguments[name]
            for name in required_parameters
        ]

        # 7. 如果用户指定了图片保存路径，则追加该参数
        if tool_name in [
            "plot_bar_chart",
            "plot_line_chart",
            "plot_scatter_chart",
        ] and "output_path" in resolved_arguments:
            tool_args.append(resolved_arguments["output_path"])

        # 8. 执行工具
        result = run_tool(tool_name, *tool_args)

        if result is None:
            print(f"[Executor] 第 {step_number} 步执行失败，停止任务。")
            return None

        # 9. 保存当前步骤的执行结果
        step_results[step_number] = result

        print(f"[Executor] 第 {step_number} 步执行成功。")

    # 10. 返回最后一步的执行结果
    print("\n===== 任务计划执行完成 =====")

    last_step = plan["steps"][-1]["step"]

    return step_results[last_step]


def run_planned_agent(user_message):
    """先生成任务计划，再按照计划执行工具。"""

    # 1. 生成任务计划
    plan = plan_task(user_message)

    if plan is None:
        print("[Agent] 无法生成有效计划，任务终止。")
        return None

    # 2. 执行任务计划
    result = execute_plan(plan)

    if result is None:
        print("[Agent] 任务执行失败。")
        return None

    # 3. 返回最终结果
    print("\n[Agent] 计划任务执行成功。")

    return result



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
    "plot_bar_chart": plot_bar_chart,
    "plot_line_chart": plot_line_chart,
    "plot_scatter_chart": plot_scatter_chart,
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
    "plot_bar_chart": ["df", "x_column", "y_column"],
    "plot_line_chart": ["df", "x_column", "y_column"],
    "plot_scatter_chart": ["df", "x_column", "y_column"],
}

# ==============================
#
# ==============================
def validate_filter_operator(user_message, arguments):
    """检查模型生成的筛选运算符是否符合用户要求。"""

    expected_operators = {
        "大于等于": ">=",
        "小于等于": "<=",
        "大于": ">",
        "小于": "<",
        "等于": "==",
    }

    for keyword, operator in expected_operators.items():
        if keyword in user_message:
            return arguments.get("operator") == operator

    return False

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

    # 如果用户指定了图片保存路径，则追加该参数
    if tool_name in [
        "plot_bar_chart",
        "plot_line_chart",
        "plot_scatter_chart",
    ] and "output_path" in arguments:
        tool_args.append(arguments["output_path"])

    return tool_args
# ==============================
# 5. Function Calling Schema
# ==============================

FUNCTION_SCHEMAS = [
    {
    "type": "function",
    "function": {
        "name": "filter_data",
        "description": (
            "根据指定列、比较运算符和值筛选数据。"
            "必须根据用户的筛选要求选择正确的运算符："
            "等于使用 ==，大于使用 >，小于使用 <,"
            "大于等于使用 >=，小于等于使用 <=。"
            ),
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
    },
    {
        "type": "function",
        "function": {
            "name": "plot_bar_chart",
            "description": "根据指定的两列数据生成柱状图并保存为 PNG 图片",
            "parameters": {
                "type": "object",
                "properties": {
                    "x_column": {
                        "type": "string",
                        "description": "横轴对应的列名"
                    },
                    "y_column": {
                        "type": "string",
                        "description": "纵轴对应的列名"
                    },
                    "output_path": {
                        "type": "string",
                        "description": "图片保存路径，可选，默认 reports/bar_chart.png"
                    }
                },
                "required": ["x_column", "y_column"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "plot_line_chart",
            "description": "根据指定的两列数据生成折线图并保存为 PNG 图片",
            "parameters": {
                "type": "object",
                "properties": {
                    "x_column": {
                        "type": "string",
                        "description": "横轴对应的列名"
                    },
                    "y_column": {
                        "type": "string",
                        "description": "纵轴对应的列名"
                    },
                    "output_path": {
                        "type": "string",
                        "description": "图片保存路径，可选，默认 reports/line_chart.png"
                    }
                },
                "required": ["x_column", "y_column"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "plot_scatter_chart",
            "description": "根据指定的两列数据生成散点图并保存为 PNG 图片",
            "parameters": {
                "type": "object",
                "properties": {
                    "x_column": {
                        "type": "string",
                        "description": "横轴对应的列名"
                    },
                    "y_column": {
                        "type": "string",
                        "description": "纵轴对应的列名"
                    },
                    "output_path": {
                        "type": "string",
                        "description": "图片保存路径，可选，默认 reports/scatter_chart.png"
                    }
                },
                "required": ["x_column", "y_column"]
            }
        }
    }
]


# ==============================
# 6. 工具执行函数
# ==============================

def run_tool(tool_name, *args):
    """根据工具名称执行对应的 Python 函数。"""

    # 1. 检查工具名称是否合法
    if not isinstance(tool_name, str) or tool_name not in TOOLS:
        print(f"不存在的工具：{tool_name}")
        return None

    # 2. 获取对应的工具函数
    tool = TOOLS[tool_name]

    # 3. 执行工具并处理参数错误
    try:
        result = tool(*args)
        return result

    except TypeError as e:
        print(f"工具参数错误：{e}")
        return None

# ==============================
# 7. 处理模型的工具调用
# ==============================


def handle_tool_call(tool_call, df, user_message):
    """解析模型的工具调用请求，并执行对应工具。"""

    try:
        # 1. 获取模型返回的工具名称、参数和调用 ID
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        tool_call_id = tool_call.id

        print(f"[Debug] 模型传入的参数：{arguments}")
        print(f"[Debug] 原始用户需求：{user_message}")
        print(f"[Agent] 模型请求调用工具：{tool_name}")

        # 2. 检查工具是否存在
        if tool_name not in TOOLS:
            print(f"不支持的工具：{tool_name}")
            return None, df

        # 3. 检查是否已经加载 CSV
        if tool_name != "load_csv" and df is None:
            print("请先加载 CSV 数据，再执行数据分析。")
            return None, df

        # 4. 检查筛选运算符是否符合用户要求
        if tool_name == "filter_data":
            if not validate_filter_operator(user_message, arguments):
                print("[Agent] 筛选运算符与用户要求不一致，阻止执行。")

                tool_message = {
                    "role": "tool",
                    "tool_call_id": tool_call_id,
                    "content": (
                        "PARAMETER_VALIDATION_ERROR:筛选运算符与用户原始要求不一致。"
                        "请重新检查用户的筛选条件，生成正确的运算符后再次调用工具。"
                        "不要声称筛选已经完成。"
                    )
                }

                return tool_message, df

        # 5. 自动组装参数并执行工具
        tool_args = get_tool_arguments(tool_name, arguments, df)
        result = run_tool(tool_name, *tool_args)

        # 6. 如果执行的是 CSV 加载工具，更新 DataFrame
        if tool_name == "load_csv":
            df = result

        # 7. 检查工具是否执行成功
        if result is None:
            return None, df

        print(f"[Agent] 工具执行成功：{tool_name}")

        # 8. 构造工具执行结果消息
        tool_message = {
            "role": "tool",
            "tool_call_id": tool_call_id,
            "content": str(result)
        }

        # 9. 返回工具消息和最新的 DataFrame
        return tool_message, df

    except KeyError as e:
        print(f"工具参数缺失：{e}")
        return None, df



# ==============================
# 8. Agent 主循环
# ==============================

def run_agent(user_message):
    """运行 Agent,支持连续对话和工具调用。"""

    global conversation_history, current_df

# 确保系统提示词只添加一次
    if not conversation_history or conversation_history[0].get("role") != "system":
        conversation_history.insert(
        0,
        {"role": "system", "content": SYSTEM_PROMPT}
    )

    # 1. 保存用户消息
    conversation_history.append(
        {"role": "user", "content": user_message}
    )

    messages = conversation_history

    # 2. 获取当前会话的数据
    df = current_df
    max_iterations = 10
    max_retries = 2
    retry_count = 0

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
        print(f"[Debug] 本次工具调用数量：{len(message.tool_calls)}")

        for call in message.tool_calls:
            print(
                f"[Debug] 工具名称：{call.function.name},"
                f"调用 ID:{call.id}"
            )

        # 5. 执行模型请求的工具
                # 5. 执行模型请求的工具
        for tool_call in message.tool_calls:
            tool_message, df = handle_tool_call(
                tool_call, df, user_message
            )

            if tool_message is None:
                return "工具执行失败，请检查工具参数或数据。"

            # 立即保存工具执行结果
            messages.append(tool_message)

            print(
                f"[Debug] 已添加工具响应："
                f"role={tool_message.get('role')}，"
                f"tool_call_id={tool_message.get('tool_call_id')}"
            )

            print(
                "[Debug] 当前消息历史：",
                [
                    (item.get("role"), item.get("tool_call_id"))
                    for item in messages
                ]
            )

            # 检查是否发生参数校验错误
            if "PARAMETER_VALIDATION_ERROR" in tool_message["content"]:
                retry_count += 1

                print(
                    f"[Agent] 参数校验失败，"
                    f"当前重试次数：{retry_count}/{max_retries}"
                )

                if retry_count > max_retries:
                    return "参数校验连续失败，已达到最大重试次数。"

        # 6. 保存最新的数据
        current_df = df

    return "Agent 已达到最大执行轮数，请重新尝试。"