
import asyncio
import sys

from mcp import Client, StdioServerParameters


async def main():
    # 1. 配置 MCP Server 子进程
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "src.mcp_server"],
    )

    # 2. 连接 MCP Server
    async with Client(server_params) as client:

        print("成功连接 DataPilot MCP Server！")

        # 3. 发现 Server 提供的工具
        tools_result = await client.list_tools()

        print("\n当前可用的 MCP 工具：")

        for tool in tools_result.tools:
            print(f"- {tool.name}: {tool.description}")

        # 4. 调用 CSV 读取工具
        print("\n===== 第一步：读取 CSV =====")

        read_result = await client.call_tool(
            "read_csv",
            {"file_path": "data/students.csv"},
        )

        for item in read_result.content:
            if hasattr(item, "text"):
                print(item.text)

        # 5. 调用平均值计算工具
        print("\n===== 第二步：计算平均值 =====")

        average_result = await client.call_tool(
            "calculate_average",
            {"column": "score"},
        )

        for item in average_result.content:
            if hasattr(item, "text"):
                print(item.text)

        # 6. 调用缺失值统计工具
        print("\n===== 第三步：统计缺失值 =====")

        missing_result = await client.call_tool(
            "analyze_missing_values",
            {},
        )

        for item in missing_result.content:
            if hasattr(item, "text"):
                print(item.text)


if __name__ == "__main__":
    asyncio.run(main())
