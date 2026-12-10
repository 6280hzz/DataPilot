import json
import asyncio

import src.session as session
from src.mcp_adapter import MCPAdapter
from src.observability import (
    observe_tool,
    log_info,
    log_warning,
    log_error,
)

from src.registry import (
    TOOLS,
    TOOL_DESCRIPTIONS,
    TOOL_PARAMETERS,
    FUNCTION_SCHEMAS,
)

from src.planner import (
    PLANNING_SYSTEM_PROMPT,
    validate_plan,
    plan_task,
)


# ==============================
# 1. 会话状态管理
# ==============================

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



# ==============================
# Planning 执行器
# ==============================

def execute_plan(plan):
    """按照任务计划依次执行工具。"""

    # 1. 检查计划是否合法
    is_valid, error_message = validate_plan(plan)

    if not is_valid:
        log_warning(
            f"Agent 计划校验失败：{error_message}",
            extra={
                "source_module": "agent",
                "component": "planner",
            },
        )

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
            log_warning(
                f"Agent 第 {step_number} 步执行失败",
                extra={
                    "source_module": "agent",
                    "component": "executor",
                    "step": step_number,
                    "tool_name": tool_name,
                },
            )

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
    session.reset_session()

    print("当前会话已重置。")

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
# 6. 工具执行函数
# ==============================


def run_tool(tool_name, *args):
    """根据工具名称执行对应的 Python 函数，并记录监控信息。"""

    # 1. 检查工具名称是否合法
    if not isinstance(tool_name, str) or tool_name not in TOOLS:
        print(f"不存在的工具：{tool_name}")
        return None

    # 2. 获取对应的工具函数
    tool = TOOLS[tool_name]

    # 3. 使用可观测性装饰器监控工具执行
    observed_tool = observe_tool(tool_name)(tool)

    # 4. 执行工具并处理参数错误
    try:
        result = observed_tool(*args)
        return result

    except Exception as e:
        print(f"工具执行失败 [{tool_name}]：{type(e).__name__}: {e}")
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


async def handle_mcp_tool_call(tool_call, adapter):
    """执行 MCP 工具并构造标准工具响应消息。"""

    tool_name = tool_call.function.name
    arguments = json.loads(tool_call.function.arguments)
    tool_call_id = tool_call.id

    log_info(
        f"开始调用 MCP 工具：{tool_name}",
        extra={
            "source_module": "agent",
            "tool_name": tool_name,
        },
    )

    try:
        result = await adapter.call_tool(
            tool_name,
            arguments,
        )

        content = str(result)

    except Exception as e:
        log_error(
            f"MCP 工具执行失败：{type(e).__name__}: {e}",
            extra={
                "source_module": "agent",
                "tool_name": tool_name,
                "exception_type": type(e).__name__,
            },
        )

        content = f"MCP 工具执行失败：{type(e).__name__}: {e}"

    return {
        "role": "tool",
        "tool_call_id": tool_call_id,
        "content": content,
    }



# ==============================
# 8. Agent 主循环
# ==============================

def run_agent(user_message):
    """同步入口：运行 Agent。"""
    return asyncio.run(run_agent_async(user_message))


async def run_agent_async(user_message):
    """异步执行入口：管理 MCP 连接生命周期。"""

    adapter = MCPAdapter()

    try:
        try:
            await adapter.connect()

            log_info(
                "MCP Server 连接成功",
                extra={
                    "source_module": "agent",
                    "component": "mcp",
                },
            )

        except Exception as e:
            log_warning(
                f"MCP 连接失败，将仅使用本地工具：{type(e).__name__}: {e}",
                extra={
                    "source_module": "agent",
                    "component": "mcp",
                    "exception_type": type(e).__name__,
                },
            )

        return await _run_agent_loop(user_message, adapter)

    except Exception as e:
        log_error(
            f"Agent 执行异常：{type(e).__name__}: {e}",
            extra={
                "source_module": "agent",
                "exception_type": type(e).__name__,
            },
        )
        return f"Agent 执行失败：{e}"

    finally:
        await adapter.disconnect()


async def _run_agent_loop(user_message, adapter):
    """Agent 主循环：执行规划、模型调用和工具路由。"""
    log_info("Agent 任务开始")


    # 确保系统提示词只添加一次
    if not session.conversation_history or session.conversation_history[0].get("role") != "system":
        session.conversation_history.insert(
        0,
        {"role": "system", "content": SYSTEM_PROMPT}
    )

    # 1. 使用 RAG 检索相关知识
    try:
        from src.rag import search_knowledge

        knowledge_results = search_knowledge(
            query=user_message,
            top_k=3
        )

    except Exception as e:
        log_warning(
            f"RAG 知识检索失败：{type(e).__name__}: {e}",
            extra={
                "source_module": "agent",
                "component": "rag",
                "exception_type": type(e).__name__,
            },
        )

        print(f"[RAG] 知识检索失败：{e}")
        knowledge_results = []

    # 2. 构建增强后的用户消息
    if knowledge_results:
        knowledge_context = "\n".join(
            [
                f"{result['rank']}. {result['content']}"
                for result in knowledge_results
            ]
        )

        enhanced_message = (
            "以下是从 DataPilot 知识库检索到的参考知识：\n"
            f"{knowledge_context}\n\n"
            "请结合这些知识回答用户问题。"
            "如果参考知识不足以回答问题，请明确说明。\n\n"
            f"用户问题：{user_message}"
        )

    else:
        enhanced_message = user_message

    # 3. 保存增强后的用户消息
    session.conversation_history.append(
        {"role": "user", "content": enhanced_message}
    )

    messages = session.conversation_history
    # 合并本地 Python 工具和 MCP Server 工具
    function_schemas = (
        FUNCTION_SCHEMAS
        + adapter.get_function_schemas()
    )
    mcp_tool_names = {
    tool.name for tool in adapter.tools
    }

    # 2. 获取当前会话的数据
    df = session.current_df
    max_iterations = 10
    max_retries = 2
    retry_count = 0

    for _ in range(max_iterations):
        from src.llm import chat

        message = chat(messages, tools=function_schemas)

        if message is None:
            log_error("Agent 收到模型调用失败结果")

            return "模型调用失败，请检查 API 配置或网络。"

        # 3. 如果模型不再请求工具，保存最终回答
        if not message.tool_calls:
            session.conversation_history.append(
                {"role": "assistant", "content": message.content}
            )
            log_info("Agent 任务成功完成")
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

        for tool_call in message.tool_calls:
            tool_name = tool_call.function.name

            # 根据工具名称选择执行通道
            if tool_name in TOOLS:
                # 执行本地 Python 工具
                tool_message, df = handle_tool_call(
                    tool_call,
                    df,
                    user_message,
                )

            elif tool_name in mcp_tool_names:
                # 执行已发现的 MCP Server 工具
                tool_message = await handle_mcp_tool_call(
                    tool_call,
                    adapter,
                )

            else:
                # 拦截未注册或不可用的工具
                log_warning(
                    f"Agent 收到未知工具调用：{tool_name}",
                    extra={
                        "source_module": "agent",
                        "tool_name": tool_name,
                    },
                )

                tool_message = {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": (
                        f"工具 {tool_name} 不存在或当前不可用，"
                        "请重新选择已注册的工具。"
                    ),
                }

            if tool_message is None:
                return "工具执行失败，请检查工具参数或数据。"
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
        session.current_df = df

    return "Agent 已达到最大执行轮数，请重新尝试。"

# ==============================
# 9. 命令行交互入口
# ==============================

if __name__ == "__main__":

    print("欢迎使用 DataPilot 智能数据分析 Agent！")
    print("输入 exit 或 quit 可以退出程序。")

    while True:

        user_input = input("\n请输入你的问题：").strip()

        if user_input.lower() in ["exit", "quit"]:
            print("DataPilot 已退出。")
            break

        if not user_input:
            continue

        result = run_agent(user_input)

        print("\n===== Agent 回答 =====")
        print(result)