
import json
from types import SimpleNamespace

import src.agent as agent
import src.llm as llm
import src.session as session
from src.tools import load_csv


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


def test_agent_retries_after_invalid_operator(monkeypatch):
    responses = [
        create_tool_message("=="),
        create_tool_message(">"),
        SimpleNamespace(
            tool_calls=[],
            content="模拟测试完成，筛选成功。"
        )
    ]

    call_count = 0

    def fake_chat(messages, tools=None):
        nonlocal call_count

        message = responses[call_count]
        call_count += 1

        return message

    monkeypatch.setattr(llm, "chat", fake_chat)

    agent.reset_conversation()
    session.current_df = load_csv("data/students.csv")

    try:
        result = agent.run_agent(
            "请筛选 score 大于 85.75 的学生。"
        )

        assert result == "模拟测试完成，筛选成功。"
        assert call_count == 3

    finally:
        agent.reset_conversation()
