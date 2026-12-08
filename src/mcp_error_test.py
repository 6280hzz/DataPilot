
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

        # 异常测试 1：未加载数据就计算平均值
        print("\n===== 异常测试 1：未加载数据 =====")

        result = await client.call_tool(
            "calculate_average",
            {"column": "score"},
        )

        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)

        # 异常测试 2：读取不存在的文件
        print("\n===== 异常测试 2：文件不存在 =====")

        result = await client.call_tool(
            "read_csv",
            {"file_path": "data/not_exist.csv"},
        )

        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)

        # 先读取正常 CSV，为第三项测试准备数据
        await client.call_tool(
            "read_csv",
            {"file_path": "data/students.csv"},
        )

        # 异常测试 3：计算不存在的列
        print("\n===== 异常测试 3：列名不存在 =====")

        result = await client.call_tool(
            "calculate_average",
            {"column": "not_exist"},
        )

        for item in result.content:
            if hasattr(item, "text"):
                print(item.text)


if __name__ == "__main__":
    asyncio.run(main())
