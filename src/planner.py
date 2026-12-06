
import json

from src.llm import chat
from src.registry import TOOLS


# ==============================
# 1. 规划系统提示词
# ==============================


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



# ==============================
# 2. 计划合法性校验
# ==============================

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

    # 3. 检查步骤是否按照编号递增排列
    for previous_step, current_step in zip(steps, steps[1:]):
        if current_step["step"] <= previous_step["step"]:
            return False, "步骤必须按照编号递增排列。"

    # 4. 检查步骤依赖关系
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

    # 5. 检查参数引用的步骤是否声明为依赖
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


# ==============================
# 3. 任务计划生成
# ==============================

def plan_task(user_message):
    """分析用户任务，并生成执行计划。"""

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
