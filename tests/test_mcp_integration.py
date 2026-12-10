import json
from types import SimpleNamespace

import pytest

import src.agent as agent
import src.llm as llm
import src.session as session


class FakeMCPAdapter:
    """模拟 MCP Adapter。"""

    def __init__(self):
        self.tools = [
            SimpleNamespace(
                name="read_csv",
                description="读取 CSV 文件",
                input_schema={
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string"}
                    },
                },
            )
        ]

        self.called_tools = []

    async def connect(self):
        return self.tools

    def get_function_schemas(self):
        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.input_schema,
                },
            }
            for tool in self.tools
        ]

    async def call_tool(self, tool_name, arguments):
        self.called_tools.append((tool_name, arguments))
        return "CSV 文件读取成功！数据行数：4"

    async def disconnect(self):
        pass


def test_agent_routes_mcp_tool_call(monkeypatch):
    """验证 Agent 能正确路由 MCP 工具调用。"""

    adapter = FakeMCPAdapter()

    monkeypatch.setattr(
        agent,
        "MCPAdapter",
        lambda: adapter
    )

    # 模拟模型返回 MCP 工具调用
    tool_call = SimpleNamespace(
        id="mcp_test_001",
        function=SimpleNamespace(
            name="read_csv",
            arguments=json.dumps({
                "file_path": "data/students.csv"
            })
        )
    )

    tool_message = SimpleNamespace(
        tool_calls=[tool_call],
        content=None
    )

    tool_message.model_dump = lambda exclude_none=True: {
        "role": "assistant",
        "tool_calls": [{
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": "read_csv",
                "arguments": tool_call.function.arguments,
            },
        }],
    }

    # 第二次模型调用返回最终答案
    final_message = SimpleNamespace(
        tool_calls=[],
        content="CSV 文件读取成功！"
    )

    responses = [tool_message, final_message]

    def fake_chat(messages, tools=None):
        # 确认 MCP 工具已进入模型可用工具列表
        tool_names = [
            item["function"]["name"]
            for item in tools
        ]
        assert "read_csv" in tool_names

        return responses.pop(0)

    monkeypatch.setattr(llm, "chat", fake_chat)

    agent.reset_conversation()

    try:
        result = agent.run_agent("读取 data/students.csv")

        assert result == "CSV 文件读取成功！"

        assert len(adapter.called_tools) == 1

        assert adapter.called_tools[0] == (
            "read_csv",
            {"file_path": "data/students.csv"}
        )

    finally:
        agent.reset_conversation()


def test_agent_routes_local_tool_call(monkeypatch):
    """验证 Agent 仍然正确调用本地 Python 工具。"""

    adapter = FakeMCPAdapter()

    monkeypatch.setattr(
        agent,
        "MCPAdapter",
        lambda: adapter
    )

    tool_call = SimpleNamespace(
        id="local_test_001",
        function=SimpleNamespace(
            name="get_average",
            arguments=json.dumps({
                "column": "score"
            })
        )
    )

    tool_message = SimpleNamespace(
        tool_calls=[tool_call],
        content=None
    )

    tool_message.model_dump = lambda exclude_none=True: {
        "role": "assistant",
        "tool_calls": [{
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": "get_average",
                "arguments": tool_call.function.arguments,
            },
        }],
    }

    final_message = SimpleNamespace(
        tool_calls=[],
        content="平均分计算完成。"
    )

    responses = [tool_message, final_message]

    def fake_chat(messages, tools=None):
        return responses.pop(0)

    monkeypatch.setattr(llm, "chat", fake_chat)

    agent.reset_conversation()
    session.current_df = None

    from src.tools import load_csv
    session.current_df = load_csv("data/students.csv")

    try:
        result = agent.run_agent("计算 score 列的平均值")

        assert result == "平均分计算完成。"

        # 本地工具执行时，不应调用 MCP Server
        assert adapter.called_tools == []

    finally:
        agent.reset_conversation()


def test_agent_fallback_when_mcp_connection_fails(monkeypatch):
    """验证 MCP 连接失败时，Agent 仍能执行本地工具。"""

    class FailedMCPAdapter:
        """模拟 MCP Server 连接失败。"""

        def __init__(self):
            self.tools = []

        async def connect(self):
            raise RuntimeError("模拟 MCP Server 连接失败")

        def get_function_schemas(self):
            return []

        async def disconnect(self):
            pass

    adapter = FailedMCPAdapter()

    monkeypatch.setattr(
        agent,
        "MCPAdapter",
        lambda: adapter
    )

    tool_call = SimpleNamespace(
        id="fallback_test_001",
        function=SimpleNamespace(
            name="get_average",
            arguments=json.dumps({
                "column": "score"
            })
        )
    )

    tool_message = SimpleNamespace(
        tool_calls=[tool_call],
        content=None
    )

    tool_message.model_dump = lambda exclude_none=True: {
        "role": "assistant",
        "tool_calls": [{
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": "get_average",
                "arguments": tool_call.function.arguments,
            },
        }],
    }

    final_message = SimpleNamespace(
        tool_calls=[],
        content="MCP 连接失败后，本地工具执行成功。"
    )

    responses = [tool_message, final_message]

    def fake_chat(messages, tools=None):
        # 即使 MCP 连接失败，本地工具仍应提供给模型
        tool_names = [
            item["function"]["name"]
            for item in tools
        ]

        assert "get_average" in tool_names
        assert "read_csv" not in tool_names

        return responses.pop(0)

    monkeypatch.setattr(llm, "chat", fake_chat)

    agent.reset_conversation()
    session.current_df = None

    from src.tools import load_csv
    session.current_df = load_csv("data/students.csv")

    try:
        result = agent.run_agent("计算 score 列的平均值")

        assert result == "MCP 连接失败后，本地工具执行成功。"

    finally:
        agent.reset_conversation()
