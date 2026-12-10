
import asyncio

import pytest

from src.mcp_adapter import MCPAdapter


class FakeClient:
    """模拟 MCP Client。"""

    async def __aexit__(self, exc_type, exc_value, traceback):
        raise RuntimeError("模拟 MCP Client 断开连接失败")


def test_disconnect_cleans_state_when_exit_fails():
    """验证断开连接失败时，Adapter 仍然清理内部状态。"""

    async def run_test():
        adapter = MCPAdapter()

        adapter.client = FakeClient()
        adapter.connected = True
        adapter.tools = ["fake_tool"]

        with pytest.raises(
            RuntimeError,
            match="模拟 MCP Client 断开连接失败",
        ):
            await adapter.disconnect()

        assert adapter.client is None
        assert adapter.tools == []
        assert adapter.connected is False

    asyncio.run(run_test())
