
from src.agent import validate_plan, execute_plan


def test_validate_valid_plan():
    """合法的任务计划应该通过校验。"""

    plan = {
        "goal": "读取学生数据并计算平均分",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "description": "读取学生数据",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is True


def test_validate_plan_not_dict():
    """计划不是字典时应该校验失败。"""

    is_valid, message = validate_plan("invalid plan")

    assert is_valid is False


def test_validate_plan_empty_goal():
    """goal 为空或只有空格时应该校验失败。"""

    plan = {
        "goal": "   ",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False


def test_validate_plan_zero_step():
    """步骤编号为 0 时应该校验失败。"""

    plan = {
        "goal": "读取学生数据",
        "steps": [
            {
                "step": 0,
                "tool": "load_csv",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False


def test_validate_plan_bool_step():
    """步骤编号为 True 时应该校验失败。"""

    plan = {
        "goal": "读取学生数据",
        "steps": [
            {
                "step": True,
                "tool": "load_csv",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False


def test_validate_plan_invalid_tool():
    """使用不存在的工具时应该校验失败。"""

    plan = {
        "goal": "删除数据库",
        "steps": [
            {
                "step": 1,
                "tool": "delete_database",
                "arguments": {},
                "depends_on": []
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False


def test_validate_plan_dependencies_not_list():
    """depends_on 不是列表时应该校验失败。"""

    plan = {
        "goal": "读取学生数据",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": "1"
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False


def test_validate_plan_bool_dependency():
    """依赖编号为 True 时应该校验失败。"""

    plan = {
        "goal": "读取学生数据",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": [True]
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False


def test_validate_plan_missing_dependency():
    """依赖不存在的步骤时应该校验失败。"""

    plan = {
        "goal": "读取并分析学生数据",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            },
            {
                "step": 2,
                "tool": "get_average",
                "arguments": {
                    "df": {"from_step": 1},
                    "column": "score"
                },
                "depends_on": [99]
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False


def test_validate_plan_duplicate_dependency():
    """重复声明依赖时应该校验失败。"""

    plan = {
        "goal": "读取并分析学生数据",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            },
            {
                "step": 2,
                "tool": "get_average",
                "arguments": {
                    "df": {"from_step": 1},
                    "column": "score"
                },
                "depends_on": [1, 1]
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False


def test_validate_plan_self_dependency():
    """步骤不能依赖自己。"""

    plan = {
        "goal": "读取学生数据",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": [1]
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False


def test_validate_plan_future_dependency():
    """步骤不能依赖后续步骤。"""

    plan = {
        "goal": "读取并分析学生数据",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": [2]
            },
            {
                "step": 2,
                "tool": "get_average",
                "arguments": {
                    "df": {"from_step": 1},
                    "column": "score"
                },
                "depends_on": [1]
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False


def test_validate_plan_steps_out_of_order():
    """步骤编号必须按照递增顺序排列。"""

    plan = {
        "goal": "读取学生数据",
        "steps": [
            {
                "step": 2,
                "tool": "load_csv",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            },
            {
                "step": 1,
                "tool": "get_average",
                "arguments": {
                    "df": {"from_step": 2},
                    "column": "score"
                },
                "depends_on": [2]
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False


def test_validate_plan_undeclared_reference():
    """引用了步骤结果，却没有声明依赖时应该失败。"""

    plan = {
        "goal": "读取并分析学生数据",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            },
            {
                "step": 2,
                "tool": "get_average",
                "arguments": {
                    "df": {"from_step": 1},
                    "column": "score"
                },
                "depends_on": []
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False


def test_validate_plan_valid_step_reference():
    """正确声明依赖的参数引用应该通过校验。"""

    plan = {
        "goal": "读取学生数据并计算平均分",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "description": "读取学生数据",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            },
            {
                "step": 2,
                "tool": "get_average",
                "description": "计算学生平均分",
                "arguments": {
                    "df": {"from_step": 1},
                    "column": "score"
                },
                "depends_on": [1]
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is True


def test_execute_plan_order_and_result_reference(monkeypatch):
    """测试工具执行顺序，以及 from_step 结果传递。"""

    from src import agent

    calls = []

    def fake_run_tool(tool_name, *args):
        calls.append((tool_name, args))

        if tool_name == "load_csv":
            return "模拟的 DataFrame"

        if tool_name == "get_average":
            return 85.5

    monkeypatch.setattr(agent, "run_tool", fake_run_tool)

    plan = {
        "goal": "读取学生数据并计算平均分",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "description": "读取学生数据",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            },
            {
                "step": 2,
                "tool": "get_average",
                "description": "计算 score 平均分",
                "arguments": {
                    "df": {"from_step": 1},
                    "column": "score"
                },
                "depends_on": [1]
            }
        ]
    }

    result = execute_plan(plan)

    assert result == 85.5

    assert len(calls) == 2

    assert calls[0] == (
        "load_csv",
        ("data/students.csv",)
    )

    assert calls[1] == (
        "get_average",
        ("模拟的 DataFrame", "score")
    )


def test_execute_plan_stops_when_tool_fails(monkeypatch):
    """工具执行失败时，应该停止后续步骤。"""

    from src import agent

    calls = []

    def fake_run_tool(tool_name, *args):
        calls.append(tool_name)

        # 模拟第一步执行失败
        return None

    monkeypatch.setattr(agent, "run_tool", fake_run_tool)

    plan = {
        "goal": "读取学生数据并计算平均分",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "description": "读取学生数据",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            },
            {
                "step": 2,
                "tool": "get_average",
                "description": "计算 score 平均分",
                "arguments": {
                    "df": {"from_step": 1},
                    "column": "score"
                },
                "depends_on": [1]
            }
        ]
    }

    result = execute_plan(plan)

    assert result is None

    # 只能执行第一步，不能继续执行第二步
    assert calls == ["load_csv"]


def test_execute_plan_missing_tool_parameter(monkeypatch):
    """工具缺少必需参数时，应该停止执行。"""

    from src import agent

    calls = []

    def fake_run_tool(tool_name, *args):
        calls.append(tool_name)
        return "模拟结果"

    monkeypatch.setattr(agent, "run_tool", fake_run_tool)

    plan = {
        "goal": "读取学生数据并计算平均分",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "description": "读取学生数据",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            },
            {
                "step": 2,
                "tool": "get_average",
                "description": "计算平均分",
                "arguments": {
                    "df": {"from_step": 1}
                },
                "depends_on": [1]
            }
        ]
    }

    result = execute_plan(plan)

    assert result is None

    # 第一步成功，第二步因缺少参数而没有调用工具
    assert calls == ["load_csv"]


def test_execute_plan_extra_tool_parameter(monkeypatch):
    """工具存在多余参数时，应该停止执行。"""

    from src import agent

    calls = []

    def fake_run_tool(tool_name, *args):
        calls.append(tool_name)
        return "模拟结果"

    monkeypatch.setattr(agent, "run_tool", fake_run_tool)

    plan = {
        "goal": "读取学生数据",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "description": "读取学生数据",
                "arguments": {
                    "file_path": "data/students.csv",
                    "extra": "不应该存在的参数"
                },
                "depends_on": []
            }
        ]
    }

    result = execute_plan(plan)

    assert result is None

    # 参数校验失败，不应该调用工具
    assert calls == []


def test_execute_plan_invalid_plan_does_not_run_tool(monkeypatch):
    """计划校验失败时，不应该执行任何工具。"""

    from src import agent

    calls = []

    def fake_run_tool(tool_name, *args):
        calls.append(tool_name)
        return "模拟结果"

    monkeypatch.setattr(agent, "run_tool", fake_run_tool)

    plan = {
        "goal": "读取学生数据",
        "steps": [
            {
                "step": 0,
                "tool": "load_csv",
                "description": "读取学生数据",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            }
        ]
    }

    result = execute_plan(plan)

    assert result is None
    assert calls == []


def test_run_planned_agent_end_to_end(monkeypatch):
    """测试 Planning + Execution 完整流程。"""

    from src import agent

    calls = []

    plan = {
        "goal": "计算学生成绩平均值",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "description": "读取学生数据",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            },
            {
                "step": 2,
                "tool": "get_average",
                "description": "计算 score 平均值",
                "arguments": {
                    "df": {"from_step": 1},
                    "column": "score"
                },
                "depends_on": [1]
            }
        ]
    }

    def fake_plan_task(user_message):
        calls.append(("plan_task", user_message))
        return plan

    def fake_run_tool(tool_name, *args):
        calls.append((tool_name, *args))

        if tool_name == "load_csv":
            return "模拟 DataFrame"

        if tool_name == "get_average":
            return 85.5

    monkeypatch.setattr(agent, "plan_task", fake_plan_task)
    monkeypatch.setattr(agent, "run_tool", fake_run_tool)

    result = agent.run_planned_agent("计算学生成绩平均值")

    assert result == 85.5

    assert calls == [
        ("plan_task", "计算学生成绩平均值"),
        ("load_csv", "data/students.csv"),
        ("get_average", "模拟 DataFrame", "score")
    ]


def test_validate_plan_missing_description():
    """计划步骤缺少 description 时，应该校验失败。"""

    plan = {
        "goal": "读取学生数据",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False


def test_validate_plan_description_not_string():
    """description 不是字符串时，应该校验失败。"""

    plan = {
        "goal": "读取学生数据",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "description": 123,
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False


def test_validate_plan_empty_description():
    """description 为空字符串时，应该校验失败。"""

    plan = {
        "goal": "读取学生数据",
        "steps": [
            {
                "step": 1,
                "tool": "load_csv",
                "description": "   ",
                "arguments": {
                    "file_path": "data/students.csv"
                },
                "depends_on": []
            }
        ]
    }

    is_valid, message = validate_plan(plan)

    assert is_valid is False
