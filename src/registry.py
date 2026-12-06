
from src.tools import (
    load_csv,
    filter_data,
    get_missing_values,
    get_average,
    get_column_info,
    get_numeric_summary,
    plot_bar_chart,
    plot_line_chart,
    plot_scatter_chart,
)


# ==============================
# 1. 工具注册表
# ==============================

TOOLS = {
    "load_csv": load_csv,
    "filter_data": filter_data,
    "get_missing_values": get_missing_values,
    "get_average": get_average,
    "get_column_info": get_column_info,
    "get_numeric_summary": get_numeric_summary,
    "plot_bar_chart": plot_bar_chart,
    "plot_line_chart": plot_line_chart,
    "plot_scatter_chart": plot_scatter_chart,
}


# ==============================
# 2. 工具描述
# ==============================

TOOL_DESCRIPTIONS = {
    "load_csv": "读取 CSV 文件并返回 DataFrame",
    "filter_data": "根据指定列和值筛选数据",
    "get_missing_values": "统计每一列的缺失值数量",
    "get_average": "计算指定数值列的平均值",
    "get_column_info": "获取数据表的行数、列数和每列的数据类型",
    "get_numeric_summary": "统计所有数值列的基本情况，包括均值、标准差、最小值和最大值",
}


# ==============================
# 3. 工具参数定义
# ==============================

TOOL_PARAMETERS = {
    "get_missing_values": ["df"],
    "filter_data": ["df", "column", "operator", "value"],
    "load_csv": ["file_path"],
    "get_average": ["df", "column"],
    "get_column_info": ["df"],
    "get_numeric_summary": ["df"],
    "plot_bar_chart": ["df", "x_column", "y_column"],
    "plot_line_chart": ["df", "x_column", "y_column"],
    "plot_scatter_chart": ["df", "x_column", "y_column"],
}


# ==============================
# 4. Function Calling Schema
# ==============================

FUNCTION_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "filter_data",
            "description": (
                "根据指定列、比较运算符和值筛选数据。"
                "必须根据用户的筛选要求选择正确的运算符："
                "等于使用 ==，大于使用 >，小于使用 <,"
                "大于等于使用 >=，小于等于使用 <=。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "column": {
                        "type": "string",
                        "description": "需要筛选的列名"
                    },
                    "operator": {
                        "type": "string",
                        "enum": ["==", ">", "<", ">=", "<="],
                        "description": "比较运算符，支持等于、大于、小于、大于等于、小于等于"
                    },
                    "value": {
                        "type": "string",
                        "description": "需要匹配的值"
                    }
                },
                "required": ["column", "operator", "value"]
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
            "name": "get_average",
            "description": "计算指定数值列的平均值",
            "parameters": {
                "type": "object",
                "properties": {
                    "column": {
                        "type": "string",
                        "description": "需要计算平均值的列名"
                    }
                },
                "required": ["column"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_column_info",
            "description": "获取 CSV 数据的总行数、总列数和每一列的数据类型",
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
            "name": "get_numeric_summary",
            "description": "统计 CSV 中所有数值列的数量、均值、标准差、最小值和最大值等信息",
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
            "name": "plot_bar_chart",
            "description": "根据指定的两列数据生成柱状图并保存为 PNG 图片",
            "parameters": {
                "type": "object",
                "properties": {
                    "x_column": {
                        "type": "string",
                        "description": "横轴对应的列名"
                    },
                    "y_column": {
                        "type": "string",
                        "description": "纵轴对应的列名"
                    },
                    "output_path": {
                        "type": "string",
                        "description": "图片保存路径，可选，默认 reports/bar_chart.png"
                    }
                },
                "required": ["x_column", "y_column"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "plot_line_chart",
            "description": "根据指定的两列数据生成折线图并保存为 PNG 图片",
            "parameters": {
                "type": "object",
                "properties": {
                    "x_column": {
                        "type": "string",
                        "description": "横轴对应的列名"
                    },
                    "y_column": {
                        "type": "string",
                        "description": "纵轴对应的列名"
                    },
                    "output_path": {
                        "type": "string",
                        "description": "图片保存路径，可选，默认 reports/line_chart.png"
                    }
                },
                "required": ["x_column", "y_column"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "plot_scatter_chart",
            "description": "根据指定的两列数据生成散点图并保存为 PNG 图片",
            "parameters": {
                "type": "object",
                "properties": {
                    "x_column": {
                        "type": "string",
                        "description": "横轴对应的列名"
                    },
                    "y_column": {
                        "type": "string",
                        "description": "纵轴对应的列名"
                    },
                    "output_path": {
                        "type": "string",
                        "description": "图片保存路径，可选，默认 reports/scatter_chart.png"
                    }
                },
                "required": ["x_column", "y_column"]
            }
        }
    }
]

