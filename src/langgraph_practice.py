from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from typing import Annotated
import operator
from langgraph.types import RetryPolicy
from typing import Any
from src.planner import plan_task
from src.agent import execute_plan


# ==============================
# 1. 定义工作流状态
# ==============================

class DataAnalysisState(TypedDict):
    user_question: str
    data: str
    result: str


# ==============================
# Reducer 状态更新练习
# ==============================

class WorkflowState(TypedDict):
    steps: Annotated[list[str], operator.add]

class ErrorHandlingState(TypedDict):
    steps: Annotated[list[str], operator.add]
    error: str

def record_request(state: WorkflowState):
    """记录用户请求检查步骤"""
    return {
        "steps": ["检查用户请求"]
    }


def record_csv(state: WorkflowState):
    """记录 CSV 读取步骤"""
    return {
        "steps": ["读取 CSV 文件"]
    }

def record_analysis(state: WorkflowState):
    """记录数据分析步骤"""
    return {
        "steps": ["计算平均值"]
    }

def risky_analysis(state: WorkflowState):
    """模拟一个可能失败的分析节点"""
    raise ValueError("模拟分析失败：数据格式不正确")

def safe_analysis(state: ErrorHandlingState):
    """捕获分析异常，并将错误信息写入 State"""
    try:
        raise ValueError("模拟分析失败：数据格式不正确")

    except ValueError as e:
        return {
            "steps": ["分析执行失败"],
            "error": str(e)
        }

def successful_analysis(state: ErrorHandlingState):
    """模拟成功完成数据分析"""
    return {
        "steps": ["分析成功完成"],
        "error": ""
    }

# ==============================
# Retry 重试机制练习
# ==============================

retry_count = 0


def retry_analysis(state: ErrorHandlingState):
    """模拟前两次失败，第三次成功"""

    global retry_count
    retry_count += 1

    print(f"正在执行分析，第 {retry_count} 次")

    if retry_count < 3:
        raise ConnectionError("模拟临时网络错误")

    return {
        "steps": ["重试成功，分析完成"],
        "error": ""
    }


def route_error(state: ErrorHandlingState):
    """根据错误信息决定工作流走向"""
    if state["error"]:
        return "failed"
    return "success"


def handle_success(state: ErrorHandlingState):
    """处理成功结果"""
    return {
        "steps": ["分析成功"]
    }


def handle_failure(state: ErrorHandlingState):
    """处理失败结果"""
    return {
        "steps": ["记录错误并结束任务"]
    }

# ==============================
# 2. 初始化状态
# ==============================

initial_state = {
    "user_question": "计算 score 列的平均值",
    "data": "学生成绩数据",
    "result": ""
}


# ==============================
# 3. 查看状态
# ==============================

print("初始工作流状态：")
print(initial_state)

print("\n用户问题：", initial_state["user_question"])
print("当前数据：", initial_state["data"])
print("分析结果：", initial_state["result"])

# ==============================
# 4. 定义第一个 Node
# ==============================

def analyze_question(state: DataAnalysisState):
    """分析用户问题"""

    question = state["user_question"]

    print("\n正在分析用户问题：", question)

    return {
        "result": "准备计算 score 列的平均值"
    }


# ==============================
# 5. 定义第二个 Node
# ==============================

def generate_result(state: DataAnalysisState):
    """生成最终分析结果"""

    result = state["result"]

    print("\n最终分析结果：", result)

    return {
        "result": result + "，分析任务已完成"
    }


# ==============================
# 10. 定义请求验证节点
# ==============================

def validate_request(state: DataAnalysisState):
    """检查用户请求是否有效"""

    question = state["user_question"]

    if "平均值" in question:
        return {
            "result": "请求合法，可以执行分析"
        }

    return {
        "result": "请求不合法，暂不支持该操作"
    }


# ==============================
# 11. 定义条件路由函数
# ==============================

def route_request(state: DataAnalysisState):
    """根据验证结果决定下一步"""

    if "合法" in state["result"] and "不合法" not in state["result"]:
        return "analyze"

    return "reject"


# ==============================
# 12. 定义拒绝节点
# ==============================

def reject_request(state: DataAnalysisState):
    """处理不支持的请求"""

    print("\n请求被拒绝：", state["result"])

    return {
        "result": "该请求暂不支持"
    }


# ==============================
# 6. 手动执行 Node
# ==============================

state = initial_state.copy()

state.update(analyze_question(state))
state.update(generate_result(state))

print("\n最终 State：")
print(state)

# ==============================
# 7. 创建支持条件路由的工作流
# ==============================

builder = StateGraph(DataAnalysisState)

# 注册节点
builder.add_node("validate", validate_request)
builder.add_node("analyze", analyze_question)
builder.add_node("generate", generate_result)
builder.add_node("reject", reject_request)

# 设置入口
builder.add_edge(START, "validate")

# 添加条件路由
builder.add_conditional_edges(
    "validate",
    route_request,
    {
        "analyze": "analyze",
        "reject": "reject"
    }
)

# 设置后续执行顺序
builder.add_edge("analyze", "generate")
builder.add_edge("generate", END)
builder.add_edge("reject", END)


# ==============================
# 8. 编译工作流
# ==============================

graph = builder.compile()


# ==============================
# 9. 测试合法请求
# ==============================

print("\n===== 测试合法请求 =====")

valid_state = {
    "user_question": "计算 score 列的平均值",
    "data": "学生成绩数据",
    "result": ""
}

valid_result = graph.invoke(valid_state)

print("\n合法请求最终结果：")
print(valid_result)


# ==============================
# 10. 测试不合法请求
# ==============================

print("\n===== 测试不合法请求 =====")

invalid_state = {
    "user_question": "帮我发送一封邮件",
    "data": "",
    "result": ""
}

invalid_result = graph.invoke(invalid_state)

print("\n不合法请求最终结果：")
print(invalid_result)

# ==============================
# 11. 输出工作流结构图
# ==============================

print("\n===== LangGraph 工作流结构 =====")

print(graph.get_graph().draw_mermaid())


# ==============================
# Reducer 工作流测试
# ==============================

reducer_builder = StateGraph(WorkflowState)

reducer_builder.add_node("record_request", record_request)
reducer_builder.add_node("record_csv", record_csv)
reducer_builder.add_node("record_analysis", record_analysis)

reducer_builder.add_edge(START, "record_request")
reducer_builder.add_edge("record_request", "record_csv")
reducer_builder.add_edge("record_csv", "record_analysis")
reducer_builder.add_edge("record_analysis", END)

reducer_graph = reducer_builder.compile()

print("\n===== Reducer 状态更新测试 =====")

reducer_result = reducer_graph.invoke({
    "steps": []
})

print("最终步骤记录：")
print(reducer_result["steps"])


# ==============================
# 异常处理测试
# ==============================

print("\n===== LangGraph 异常处理测试 =====")

try:
    risky_analysis({"steps": []})
except ValueError as e:
    print("捕获到分析异常：", e)
    print("程序继续运行，没有因为异常而退出。")


# ==============================
# LangGraph 节点异常处理测试
# ==============================

error_builder = StateGraph(ErrorHandlingState)

error_builder.add_node("safe_analysis", safe_analysis)

error_builder.add_edge(START, "safe_analysis")
error_builder.add_edge("safe_analysis", END)

error_graph = error_builder.compile()

print("\n===== LangGraph 节点异常处理测试 =====")

error_result = error_graph.invoke({
    "steps": [],
    "error": ""
})

print("执行步骤：", error_result["steps"])
print("错误信息：", error_result["error"])

# ==============================
# 错误状态条件路由测试
# ==============================

print("\n===== LangGraph 错误条件路由测试 =====")

route_builder = StateGraph(ErrorHandlingState)

route_builder.add_node("safe_analysis", safe_analysis)
route_builder.add_node("success", handle_success)
route_builder.add_node("failure", handle_failure)

route_builder.add_edge(START, "safe_analysis")

route_builder.add_conditional_edges(
    "safe_analysis",
    route_error,
    {
        "success": "success",
        "failed": "failure"
    }
)

route_builder.add_edge("success", END)
route_builder.add_edge("failure", END)

route_graph = route_builder.compile()

route_result = route_graph.invoke({
    "steps": [],
    "error": ""
})

print("最终执行步骤：", route_result["steps"])
print("最终错误信息：", route_result["error"])


# ==============================
# 成功条件路由测试
# ==============================

print("\n===== LangGraph 成功条件路由测试 =====")

success_builder = StateGraph(ErrorHandlingState)

success_builder.add_node("analysis", successful_analysis)
success_builder.add_node("success", handle_success)
success_builder.add_node("failure", handle_failure)

success_builder.add_edge(START, "analysis")

success_builder.add_conditional_edges(
    "analysis",
    route_error,
    {
        "success": "success",
        "failed": "failure"
    }
)

success_builder.add_edge("success", END)
success_builder.add_edge("failure", END)

success_graph = success_builder.compile()

success_result = success_graph.invoke({
    "steps": [],
    "error": ""
})

print("最终执行步骤：", success_result["steps"])
print("最终错误信息：", success_result["error"])

# ==============================
# RetryPolicy 自动重试测试
# ==============================

print("\n===== LangGraph RetryPolicy 测试 =====")

retry_builder = StateGraph(ErrorHandlingState)

retry_builder.add_node(
    "retry_analysis",
    retry_analysis,
    retry_policy=RetryPolicy(
        max_attempts=3,
        initial_interval=0.1,
        backoff_factor=2.0,
        max_interval=1.0
    )
)

retry_builder.add_edge(START, "retry_analysis")
retry_builder.add_edge("retry_analysis", END)

retry_graph = retry_builder.compile()

retry_count = 0

retry_result = retry_graph.invoke({
    "steps": [],
    "error": ""
})

print("最终执行步骤：", retry_result["steps"])
print("最终错误信息：", retry_result["error"])
print("总执行次数：", retry_count)

# ==============================
# Day 20：LangGraph 接入 DataPilot
# 1. 定义工作流状态
# ==============================

class DataPilotState(TypedDict):
    user_question: str
    plan: Any
    result: Any
    error: str
    steps: Annotated[list[str], operator.add]

    # ==============================
# 2. 定义 LangGraph 节点
# ==============================

def planning_node(state: DataPilotState):
    """调用 DataPilot 原有的 Planner 生成任务计划。"""

    print("\n===== LangGraph：Planning 节点 =====")

    plan = plan_task(state["user_question"])

    if plan is None:
        return {
            "plan": None,
            "error": "任务计划生成失败或校验不通过",
            "steps": ["任务计划生成失败"]
        }

    return {
        "plan": plan,
        "error": "",
        "steps": ["任务计划生成成功"]
    }


def execution_node(state: DataPilotState):
    """调用 DataPilot 原有的执行器执行任务计划。"""

    print("\n===== LangGraph：Execution 节点 =====")

    result = execute_plan(state["plan"])

    if result is None:
        return {
            "result": None,
            "error": "任务执行失败",
            "steps": ["任务执行失败"]
        }

    return {
        "result": result,
        "error": "",
        "steps": ["任务执行成功"]
    }


def reject_node(state: DataPilotState):
    """处理任务失败情况。"""

    print("\n===== LangGraph：Reject 节点 =====")

    print("失败原因：", state["error"])

    return {
        "steps": ["任务已终止"]
    }

# ==============================
# 3. 定义条件路由
# ==============================

def route_after_planning(state: DataPilotState):
    """根据任务计划生成情况决定下一步。"""

    if state["plan"] is None:
        return "reject"

    return "execute"


def route_after_execution(state: DataPilotState):
    """根据任务执行结果决定下一步。"""

    if state["result"] is None:
        return "reject"

    return "success"

# ==============================
# 4. 创建 DataPilot LangGraph
# ==============================

datapilot_builder = StateGraph(DataPilotState)

# 1. 注册节点
datapilot_builder.add_node("planning", planning_node)
datapilot_builder.add_node("execution", execution_node)
datapilot_builder.add_node("reject", reject_node)

# 2. 设置入口
datapilot_builder.add_edge(START, "planning")

# 3. Planning 条件路由
datapilot_builder.add_conditional_edges(
    "planning",
    route_after_planning,
    {
        "execute": "execution",
        "reject": "reject"
    }
)

# 4. Execution 条件路由
datapilot_builder.add_conditional_edges(
    "execution",
    route_after_execution,
    {
        "success": END,
        "reject": "reject"
    }
)

# 5. Reject 节点结束工作流
datapilot_builder.add_edge("reject", END)

# 6. 编译工作流
datapilot_graph = datapilot_builder.compile()

# ==============================
# 5. 运行 DataPilot LangGraph
# ==============================

def run_datapilot_graph(user_question: str):
    """通过 LangGraph 运行 DataPilot 数据分析任务。"""

    initial_state = {
        "user_question": user_question,
        "plan": None,
        "result": None,
        "error": "",
        "steps": []
    }

    print("\n===== DataPilot LangGraph 开始运行 =====")

    final_state = datapilot_graph.invoke(initial_state)

    print("\n===== DataPilot LangGraph 执行完成 =====")
    print("执行步骤：", final_state["steps"])
    print("错误信息：", final_state["error"])
    print("最终结果：")
    print(final_state["result"])

    return final_state


if __name__ == "__main__":
    run_datapilot_graph(
        "读取 data/students.csv 文件，计算 score 列的平均值"
    )