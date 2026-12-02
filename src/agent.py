from src.tools import (
    load_csv,
    filter_data,
    get_missing_values,
    get_average_salary,
)

TOOLS = {
    "load_csv": load_csv,
    "filter_data": filter_data,
    "get_missing_values": get_missing_values,
    "get_average_salary": get_average_salary,
}

TOOL_DESCRIPTIONS = {
    "load_csv": "读取 CSV 文件并返回 DataFrame",
    "filter_data": "根据指定列和值筛选数据",
    "get_missing_values": "统计每一列的缺失值数量",
    "get_average_salary": "计算平均工资",
}

TOOL_PARAMETERS = {
    "get_missing_values": ["df"],
    "filter_data": ["df", "column", "value"],
    "load_csv": ["file_path"],
    "get_average_salary": ["salaries"],
}

FUNCTION_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "filter_data",
            "description": "根据指定列和值筛选数据",
            "parameters": {
                "type": "object",
                "properties": {
                    "column": {
                        "type": "string",
                        "description": "需要筛选的列名"
                    },
                    "value": {
                        "type": "string",
                        "description": "需要匹配的值"
                    }
                },
                "required": ["column", "value"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_missing_values",
            "description": "统计每一列的缺失值数量",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "load_csv",
            "description": "读取 CSV 文件并返回 DataFrame",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "CSV 文件路径，可选"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_average_salary",
            "description": "计算平均工资",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]


def run_tool(tool_name, *args):
    if tool_name not in TOOLS:
        print(f"工具不存在：{tool_name}")
        return None

    tool = TOOLS[tool_name]

    try:
        result = tool(*args)
        return result
    except TypeError as e:
        print(f"工具参数错误：{e}")
        return None

def handle_tool_call(tool_call, df):
    try:
        tool_name = tool_call["name"]
        arguments = tool_call["arguments"]

        if tool_name == "get_missing_values":
            return run_tool(tool_name, df)

        if tool_name == "filter_data":
            return run_tool(
                tool_name,
                df,
                arguments["column"],
                arguments["value"]
            )

        print(f"不支持的工具：{tool_name}")
        return None

    except KeyError as e:
        print(f"工具参数缺失：{e}")
        return None