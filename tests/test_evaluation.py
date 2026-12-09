
from src.evaluation import (
    evaluate_tool_selection,
    evaluate_parameters,
    evaluate_task_success,
    calculate_metrics,
    evaluate_cases,
)


def test_tool_selection_correct():
    """正确的工具选择应该返回 True"""

    assert evaluate_tool_selection(
        "get_average",
        "get_average"
    ) is True


def test_tool_selection_wrong():
    """错误的工具选择应该返回 False"""

    assert evaluate_tool_selection(
        "get_average",
        "filter_data"
    ) is False


def test_parameters_correct():
    """正确的参数应该返回 True"""

    expected = {
        "column": "score",
        "operator": ">",
        "value": 80
    }

    actual = {
        "column": "score",
        "operator": ">",
        "value": "80"
    }

    assert evaluate_parameters(expected, actual) is True


def test_parameters_wrong():
    """错误的参数应该返回 False"""

    expected = {
        "column": "score"
    }

    actual = {
        "column": "age"
    }

    assert evaluate_parameters(expected, actual) is False


def test_parameters_missing():
    """缺少参数应该返回 False"""

    expected = {
        "column": "score"
    }

    actual = {}

    assert evaluate_parameters(expected, actual) is False


def test_task_success():
    """执行成功状态应该正确判断"""

    assert evaluate_task_success(True, True) is True
    assert evaluate_task_success(True, False) is False


def test_calculate_metrics_with_tool_calls():
    """测试包含真实工具调用记录的评估指标"""

    results = [
        {
            "tool_correct": True,
            "parameter_correct": True,
            "task_success": True,
            "tool_calls": [
                {"success": True},
                {"success": True},
            ],
        },
        {
            "tool_correct": False,
            "parameter_correct": True,
            "task_success": False,
            "tool_calls": [
                {"success": True},
                {"success": False},
            ],
        },
    ]

    metrics = calculate_metrics(results)

    assert metrics["total"] == 2
    assert metrics["tool_selection_accuracy"] == 0.5
    assert metrics["parameter_accuracy"] == 1.0
    assert metrics["task_success_rate"] == 0.5
    assert metrics["execution_success_rate"] == 0.75


def test_calculate_metrics_without_tool_calls():
    """测试没有工具调用记录时的执行成功率"""

    results = [
        {
            "tool_correct": False,
            "parameter_correct": False,
            "task_success": False,
            "tool_calls": [],
        }
    ]

    metrics = calculate_metrics(results)

    assert metrics["execution_success_rate"] == 0


def test_calculate_metrics_empty():
    """空评估结果应该返回 0"""

    metrics = calculate_metrics([])

    assert metrics["total"] == 0
    assert metrics["tool_selection_accuracy"] == 0
    assert metrics["parameter_accuracy"] == 0
    assert metrics["task_success_rate"] == 0


def test_evaluate_cases():
    """验证完整评估流程"""

    cases = [
        {
            "id": "eval_test",
            "expected_tool": "get_average",
            "expected_parameters": {
                "column": "score"
            },
            "expected_success": True
        }
    ]

    actual_results = {
    "eval_test": {
        "tool": "get_average",
        "parameters": {
            "column": "score"
        },
        "success": True,
        "tool_calls": [
            {
                "tool_name": "get_average",
                "parameters": {
                    "column": "score"
                },
                "success": True
            }
        ]
    }
}

    evaluation = evaluate_cases(cases, actual_results)

    assert evaluation["metrics"]["total"] == 1
    assert evaluation["metrics"]["tool_selection_accuracy"] == 1.0
    assert evaluation["metrics"]["parameter_accuracy"] == 1.0
    assert evaluation["metrics"]["task_success_rate"] == 1.0



def test_run_agent_evaluation(monkeypatch):
    """测试真实评估执行器的数据采集流程"""

    from src import evaluation
    from src.observability import (
        TOOL_CALL_HISTORY,
        clear_tool_call_history,
    )

    clear_tool_call_history()


def test_run_agent_evaluation_skips_load_csv(monkeypatch):
    """验证评估器跳过 load_csv，选择真正的业务工具"""

    from src import evaluation
    from src.observability import (
        TOOL_CALL_HISTORY,
        clear_tool_call_history,
    )

    clear_tool_call_history()

    def fake_run_agent(user_input):
        TOOL_CALL_HISTORY.extend([
            {
                "tool_name": "load_csv",
                "parameters": {},
                "success": True,
                "latency": 0.02,
                "trace_id": "test-trace-1",
            },
            {
                "tool_name": "get_average",
                "parameters": {"column": "score"},
                "success": True,
                "latency": 0.01,
                "trace_id": "test-trace-2",
            },
        ])

        return "平均值为 85.75"

    monkeypatch.setattr(
        evaluation,
        "run_agent",
        fake_run_agent
    )

    cases = [{
        "id": "eval_test",
        "user_input": "计算 score 列的平均值",
        "expected_tool": "get_average",
        "expected_parameters": {"column": "score"},
        "expected_success": True,
    }]

    actual_results = evaluation.run_agent_evaluation(cases)

    result = actual_results["eval_test"]

    assert result["tool"] == "get_average"
    assert result["parameters"] == {"column": "score"}
    assert result["success"] is True

    # load_csv 应保留在完整工具调用记录中
    assert len(result["tool_calls"]) == 2
    assert result["tool_calls"][0]["tool_name"] == "load_csv"


    def fake_run_agent(user_input):
        TOOL_CALL_HISTORY.append({
            "tool_name": "get_average",
            "parameters": {"column": "score"},
            "success": True,
            "latency": 0.01,
            "trace_id": "test-trace",
        })

        return "平均值为 85.75"

    monkeypatch.setattr(
        evaluation,
        "run_agent",
        fake_run_agent
    )

    cases = [{
        "id": "eval_test",
        "user_input": "计算 score 列的平均值",
        "expected_tool": "get_average",
        "expected_parameters": {"column": "score"},
        "expected_success": True,
    }]

    actual_results = evaluation.run_agent_evaluation(cases)

    result = actual_results["eval_test"]

    assert result["tool"] == "get_average"
    assert result["parameters"] == {"column": "score"}
    assert result["success"] is True
    assert result["answer"] == "平均值为 85.75"
    assert len(result["tool_calls"]) == 1

    evaluation_result = evaluation.evaluate_cases(
        cases,
        actual_results
    )

    assert evaluation_result["metrics"]["tool_selection_accuracy"] == 1.0
    assert evaluation_result["metrics"]["parameter_accuracy"] == 1.0


def test_save_evaluation_report(tmp_path, monkeypatch):
    """测试评估报告能否正确保存为 JSON"""

    import json
    from src.evaluation import save_evaluation_report

    # 将当前工作目录切换到 pytest 临时目录
    monkeypatch.chdir(tmp_path)

    evaluation = {
        "results": [
            {
                "id": "eval_test",
                "tool_correct": True,
                "parameter_correct": True,
                "task_success": True,
                "tool_calls": [],
            }
        ],
        "metrics": {
            "total": 1,
            "tool_selection_accuracy": 1.0,
            "parameter_accuracy": 1.0,
            "task_success_rate": 1.0,
            "execution_success_rate": 1.0,
        },
    }

    report_path = save_evaluation_report(evaluation)

    assert report_path.exists()

    with report_path.open("r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data == evaluation
