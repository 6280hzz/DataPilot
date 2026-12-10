import sys

from mcp import Client, StdioServerParameters


class MCPAdapter:
    """DataPilot MCP 工具适配器。"""

    def __init__(self):
        self.client = None
        self.tools = []
        self.connected = False

    async def connect(self):
        """连接 MCP Server，并发现可用工具。"""

        server_params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "src.mcp_server"],
        )

        try:
            self.client = Client(server_params)
            await self.client.__aenter__()
            self.connected = True

            result = await self.client.list_tools()
            self.tools = result.tools

            return self.tools

        except Exception:
            await self.disconnect()
            raise

    def get_function_schemas(self):
        """将 MCP 工具转换为 Function Calling Schema。"""

        function_schemas = []

        for tool in self.tools:
            function_schemas.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.input_schema,
                },
            })

        return function_schemas

    async def call_tool(self, tool_name, arguments):
        """调用 MCP 工具并提取执行结果。"""

        if self.client is None or not self.connected:
            raise RuntimeError("MCP Client 尚未连接，请先调用 connect()。")

        result = await self.client.call_tool(
            tool_name,
            arguments,
        )

        # 检查 MCP 工具是否执行失败
        if getattr(result, "is_error", False):
            error_messages = [
                item.text
                for item in result.content
                if hasattr(item, "text")
            ]
            raise RuntimeError(
                "\n".join(error_messages) or "MCP 工具执行失败"
            )

        # 提取文本内容
        text_results = [
            item.text
            for item in result.content
            if hasattr(item, "text")
        ]

        return "\n".join(text_results)
    

    
    async def disconnect(self):
        """断开 MCP Server 连接，并确保内部状态得到清理。"""

        try:
            if self.client is not None and self.connected:
                await self.client.__aexit__(None, None, None)

        finally:
            self.client = None
            self.tools = []
            self.connected = False
