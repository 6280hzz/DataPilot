import json
from pathlib import Path
from src import session
from src.tools import load_csv
from src.registry import TOOLS
from src.agent import run_agent
from src.observability import (
    get_tool_call_history,
    clear_tool_call_history,
)


# ==============================
# 1. 加载评估数据集
# ==============================

def load_evaluation_cases(file_path="data/evaluation_cases.json"):
    """加载标准化评估用例"""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"评估文件不存在：{file_path}")

    with path.open("r", encoding="utf-8") as file:
        cases = json.load(file)

    if not isinstance(cases, list):
        raise ValueError("评估数据集必须是列表")

    return cases


# ==============================
# 2. 工具选择准确率
# ==============================

def evaluate_tool_selection(expected_tool, actual_tool):
    """判断工具选择是否正确"""

    return expected_tool == actual_tool


# ==============================
# 3. 参数准确率
# ==============================

def evaluate_parameters(expected_parameters, actual_parameters):
    """判断工具参数是否正确"""

    expected_parameters = expected_parameters or {}
    actual_parameters = actual_parameters or {}

    if set(expected_parameters.keys()) != set(actual_parameters.keys()):
        return False

    for key, expected_value in expected_parameters.items():
        actual_value = actual_parameters.get(key)

        # 兼容数字和数字字符串
        if str(expected_value) != str(actual_value):
            return False

    return True


# ==============================
# 4. 任务成功率
# ==============================

def evaluate_task_success(expected_success, actual_success):
    """判断任务执行结果是否符合预期"""

    return expected_success == actual_success


# ==============================
# 5. 汇总评估结果
# ==============================

def calculate_metrics(results):
    """计算各项评估指标"""

    total = len(results)

    if total == 0:
        return {
            "total": 0,
            "tool_selection_accuracy": 0,
            "parameter_accuracy": 0,
            "task_success_rate": 0,
            "execution_success_rate": 0,
        }

    tool_correct = sum(
        result["tool_correct"] for result in results
    )

    parameter_correct = sum(
        result["parameter_correct"] for result in results
    )

    task_success = sum(
        result["task_success"] for result in results
    )

    # 统计真实工具调用执行成功率
    all_tool_calls = [
        call
        for result in results
        for call in result.get("tool_calls", [])
    ]

    if all_tool_calls:
        execution_success_rate = (
            sum(call["success"] for call in all_tool_calls)
            / len(all_tool_calls)
        )
    else:
        execution_success_rate = 0

    return {
        "total": total,
        "tool_selection_accuracy": tool_correct / total,
        "parameter_accuracy": parameter_correct / total,
        "task_success_rate": task_success / total,
        "execution_success_rate": execution_success_rate,
    }


# ==============================
# 6. 运行评估
# ==============================

def evaluate_cases(cases, actual_results):
    """将实际结果与标准答案进行比较"""

    results = []

    for case in cases:
        case_id = case["id"]

        actual = actual_results.get(case_id, {})

        tool_correct = evaluate_tool_selection(
            case["expected_tool"],
            actual.get("tool")
        )

        parameter_correct = evaluate_parameters(
            case.get("expected_parameters", {}),
            actual.get("parameters", {})
        )

        # 检查目标工具是否真正执行成功
        expected_tool_success = any(
            call.get("tool_name") == case["expected_tool"]
            and call.get("success", False)
            for call in actual.get("tool_calls", [])
        )

        # 任务成功必须同时满足：
        # 1. 工具选择正确
        # 2. 参数正确
        # 3. 目标工具执行成功
        actual_task_success = (
            tool_correct
            and parameter_correct
            and expected_tool_success
        )

        task_success = evaluate_task_success(
            case.get("expected_success", True),
            actual_task_success
        )

        results.append({
            "id": case_id,
            "tool_correct": tool_correct,
            "parameter_correct": parameter_correct,
            "task_success": task_success,
            "tool_calls": actual.get("tool_calls", []),
        })

    metrics = calculate_metrics(results)

    return {
        "results": results,
        "metrics": metrics,
    }


# ==============================
# 7. 真实 Agent 评估
# ==============================



def run_agent_evaluation(cases):
    """使用真实 Agent 执行评估用例"""

    actual_results = {}

    students_csv_path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "students.csv"
    )

    original_load_csv = TOOLS["load_csv"]

    try:
        # 预先加载学生数据
        evaluation_df = load_csv(students_csv_path)

        if evaluation_df is None:
            raise RuntimeError(
                f"评估数据加载失败：{students_csv_path}"
            )

        # 评估期间，load_csv 始终返回学生数据
        TOOLS["load_csv"] = lambda file_path=None: evaluation_df

        for case in cases:
            case_id = case["id"]
            user_input = case["user_input"]

            print(f"\n===== 正在评估：{case_id} =====")
            print(f"用户问题：{user_input}")

            session.reset_session()
            clear_tool_call_history()

            # 每条用例使用同一份学生数据
            session.current_df = evaluation_df.copy()

            answer = run_agent(user_input)

            print(f"Agent 回答：{answer}")

            history = get_tool_call_history()

            evaluation_calls = [
                call
                for call in history
                if call["tool_name"] != "load_csv"
            ]

            if evaluation_calls:
                first_call = evaluation_calls[0]

                actual_results[case_id] = {
                    "tool": first_call["tool_name"],
                    "parameters": first_call["parameters"],
                    "success": all(
                        call["success"] for call in history
                    ),
                    "answer": answer,
                    "tool_calls": history,
                }
            else:
                actual_results[case_id] = {
                    "tool": None,
                    "parameters": {},
                    "success": False,
                    "answer": answer,
                    "tool_calls": history,
                }

    finally:
        # 恢复原始工具，避免影响正常 Agent
        TOOLS["load_csv"] = original_load_csv

        # 清理会话和工具调用记录
        session.reset_session()
        clear_tool_call_history()

    return actual_results





def print_evaluation_report(evaluation):
    """打印 Agent 评估报告"""

    print("\n===== DataPilot Agent Evaluation Report =====")

    for result in evaluation["results"]:
        print(f"\n用例：{result['id']}")
        print(f"工具选择正确：{result['tool_correct']}")
        print(f"参数正确：{result['parameter_correct']}")
        print(f"任务成功：{result['task_success']}")

    print("\n===== Evaluation Metrics =====")

    for name, value in evaluation["metrics"].items():
        if isinstance(value, float):
            print(f"{name}: {value:.2%}")
        else:
            print(f"{name}: {value}")

# ==============================
# 8. 保存评估报告
# ==============================

def save_evaluation_report(evaluation):
    """将评估结果保存为 JSON 文件"""

    report_dir = Path("reports")
    report_dir.mkdir(parents=True, exist_ok=True)

    report_path = report_dir / "evaluation_report.json"

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(
            evaluation,
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"\n评估报告已保存：{report_path}")

    return report_path



# ==============================
# 9. 评估模块运行入口
# ==============================

if __name__ == "__main__":

    import argparse

    parser = argparse.ArgumentParser(
        description="DataPilot Agent Evaluation"
    )

    parser.add_argument(
        "--real",
        action="store_true",
        help="运行真实 Agent 评估，会调用 DeepSeek API"
    )

    args = parser.parse_args()

    cases = load_evaluation_cases()

    if args.real:

        print("===== 开始真实 Agent 评估 =====")
        print("注意：本次运行将调用 DeepSeek API。")

        actual_results = run_agent_evaluation(cases)

    else:

        print("===== 模拟评估模式 =====")

        actual_results = {
            "eval_001": {
                "tool": "get_average",
                "parameters": {
                    "column": "score"
                },
                "success": True,
                "tool_calls": [
                    {"success": True}
                ],
            },
            "eval_002": {
                "tool": "get_missing_values",
                "parameters": {},
                "success": True,
                "tool_calls": [
                    {"success": True}
                ],
            },
            "eval_003": {
                "tool": "filter_data",
                "parameters": {
                    "column": "score",
                    "operator": ">",
                    "value": "80"
                },
                "success": True,
                "tool_calls": [
                    {"success": True}
                ],
            },
        }

    evaluation_result = evaluate_cases(
        cases,
        actual_results
    )

    print_evaluation_report(evaluation_result)

    save_evaluation_report(evaluation_result)
