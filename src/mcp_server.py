
from mcp.server import MCPServer

from src.tools import load_csv, get_average, get_missing_values


# ==============================
# 1. 创建 MCP Server
# ==============================

mcp = MCPServer("DataPilot")


# 保存当前会话的数据
current_df = None


# ==============================
# 2. 注册 CSV 读取工具
# ==============================

@mcp.tool()
def read_csv(file_path: str = "data/sample.csv") -> str:
    """读取 CSV 文件，并将数据保存到当前 MCP Server 会话中。"""

    global current_df

    current_df = load_csv(file_path)

    if current_df is None:
        return f"读取失败：文件不存在，路径为 {file_path}"

    return (
        f"CSV 文件读取成功！\n"
        f"文件路径：{file_path}\n"
        f"数据行数：{len(current_df)}\n"
        f"数据列名：{', '.join(current_df.columns.tolist())}"
    )


# ==============================
# 3. 注册平均值计算工具
# ==============================

@mcp.tool()
def calculate_average(column: str) -> str:
    """计算当前已加载 CSV 文件中指定数值列的平均值。"""

    if current_df is None:
        return "请先调用 read_csv 工具读取 CSV 文件。"

    if column not in current_df.columns:
        return f"计算失败：数据中不存在 {column} 列。"

    try:
        average = get_average(current_df, column)
        return f"{column} 列的平均值为：{average}"
    except Exception as e:
        return f"计算失败：{str(e)}"

@mcp.tool()
def analyze_missing_values() -> str:
    """统计当前已加载 CSV 文件中每一列的缺失值数量。"""

    if current_df is None:
        return "请先调用 read_csv 工具读取 CSV 文件。"

    try:
        missing_counts = get_missing_values(current_df)
        return (
            "各列缺失值统计：\n"
            + missing_counts.to_string()
        )
    except Exception as e:
        return f"统计失败：{str(e)}"


# ==============================
# 4. 启动 MCP Server
# ==============================

if __name__ == "__main__":
    mcp.run()
