
import json
from types import SimpleNamespace

import src.agent as agent
import src.llm as llm
from src.tools import load_csv


# 模拟模型返回的工具调用
def create_tool_message(operator):
    tool_call = SimpleNamespace(
        id=f"test_call_{operator}",
        function=SimpleNamespace(
            name="filter_data",
            arguments=json.dumps({
                "column": "score",
                "operator": operator,
                "value": "85.75"
            })
        )
    )

    message = SimpleNamespace(
        tool_calls=[tool_call],
        content=None
    )

    message.model_dump = lambda exclude_none=True: {
        "role": "assistant",
        "tool_calls": [{
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": "filter_data",
                "arguments": tool_call.function.arguments
            }
        }]
    }

    return message


# 模拟模型的三次响应
responses = [
    create_tool_message("=="),
    create_tool_message(">"),
    SimpleNamespace(
        tool_calls=[],
        content="模拟测试完成，筛选成功。"
    )
]

call_count = 0


def fake_chat(messages):
    global call_count

    message = responses[call_count]
    call_count += 1

    print(f"\n[模拟模型] 第 {call_count} 次请求")

    return message


# 替换真实模型调用
llm.chat = fake_chat

# 重置会话并加载测试数据
agent.reset_conversation()
agent.current_df = load_csv("data/students.csv")

# 运行 Agent
result = agent.run_agent(
    "请筛选 score 大于 85.75 的学生。"
)

print("\n最终结果：")
print(result)
print("模型请求次数：", call_count)
