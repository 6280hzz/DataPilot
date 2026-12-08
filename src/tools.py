from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import sys
# 配置中文字体
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False


def load_csv(file_path=None):
    """读取 CSV 文件并返回 DataFrame."""

    if file_path is None:
        file_path = (
            Path(__file__).resolve().parent.parent
            / "data"
            / "sample.csv"
        )

    try:
        df = pd.read_csv(file_path)
        return df
    except FileNotFoundError:
        print(f"文件不存在：{file_path}", file=sys.stderr)
        return None


def get_average(df, column):
    """计算指定数值列的平均值。"""

    average = df[column].mean()

    return average

def group_by_summary(df, group_column, target_column):
    result = df.groupby(group_column)[target_column].mean()
    return result


def get_missing_values(df):
    missing_counts = df.isnull().sum()
    return missing_counts

def get_column_info(df):
    row_count = len(df)
    column_count = len(df.columns)
    column_types = df.dtypes

    return row_count, column_count, column_types

def get_numeric_summary(df):
    return df.describe()


def plot_bar_chart(df, x_column, y_column, output_path="reports/bar_chart.png"):
    """根据 DataFrame 中的两列数据生成柱状图。"""

    if x_column not in df.columns or y_column not in df.columns:
        print("指定的列不存在")
        return None

    try:
        plt.figure(figsize=(10, 6))

        plt.bar(df[x_column].astype(str), df[y_column])

        plt.xlabel(x_column)
        plt.ylabel(y_column)
        plt.title(f"{y_column} by {x_column}")

        plt.xticks(rotation=45)
        plt.tight_layout()

        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        plt.savefig(output_file, dpi=150)
        plt.close()

        print(f"柱状图已保存：{output_file}")
        return str(output_file)

    except (TypeError, ValueError) as e:
        print(f"生成柱状图失败：{e}")
        plt.close()
        return None




def plot_line_chart(df, x_column, y_column, output_path="reports/line_chart.png"):
    """根据 DataFrame 中的两列数据生成折线图。"""

    if x_column not in df.columns or y_column not in df.columns:
        print("指定的列不存在")
        return None

    try:
        plt.figure(figsize=(10, 6))

        plt.plot(
            df[x_column],
            df[y_column],
            marker="o"
        )

        plt.xlabel(x_column)
        plt.ylabel(y_column)
        plt.title(f"{y_column} by {x_column}")

        plt.xticks(rotation=45)
        plt.tight_layout()

        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        plt.savefig(output_file, dpi=150)
        plt.close()

        print(f"折线图已保存：{output_file}")
        return str(output_file)

    except (TypeError, ValueError) as e:
        print(f"生成折线图失败：{e}")
        plt.close()
        return None




def plot_scatter_chart(df, x_column, y_column, output_path="reports/scatter_chart.png"):
    """根据 DataFrame 中的两列数据生成散点图。"""

    if x_column not in df.columns or y_column not in df.columns:
        print("指定的列不存在")
        return None

    try:
        plt.figure(figsize=(10, 6))

        plt.scatter(df[x_column], df[y_column])

        plt.xlabel(x_column)
        plt.ylabel(y_column)
        plt.title(f"{y_column} vs {x_column}")

        plt.tight_layout()

        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        plt.savefig(output_file, dpi=150)
        plt.close()

        print(f"散点图已保存：{output_file}")
        return str(output_file)

    except (TypeError, ValueError) as e:
        print(f"生成散点图失败：{e}")
        plt.close()
        return None



def filter_data(df, column, operator, value):
    if column not in df.columns:
        print(f"列不存在：{column}")
        return None

    operations = {
        "==": lambda series, target: series == target,
        ">": lambda series, target: series > target,
        "<": lambda series, target: series < target,
        ">=": lambda series, target: series >= target,
        "<=": lambda series, target: series <= target,
    }

    if operator not in operations:
        print(f"不支持的运算符：{operator}")
        return None

    try:
        target = pd.to_numeric(value)
        series = pd.to_numeric(df[column])
    except (ValueError, TypeError):
        target = value
        series = df[column]

    filtered_df = df[operations[operator](series, target)]

    return filtered_df



def analyze_employees():
    """分析员工数据。"""

    df = load_csv()

    if df is None:
        return None
   
    result = {
        "员工总人数": len(df),
        "平均年龄": round(df["age"].mean(), 2),
        "平均工资": round(get_average(df, "salary"), 2),
        "各城市员工人数": df["city"].value_counts().to_dict(),
    }

    return result



if __name__ == "__main__":
    data = load_csv()

    print("===== 员工原始数据 =====")
    print(data)

    print("\n===== 学生数据 =====")
    students = load_csv("data/students.csv")
    print(students)

    print("\n===== 北京员工筛选结果 =====")
    beijing_employees = filter_data(data, "city", "北京")
    print(beijing_employees)

    print("\n===== 各城市平均工资 =====")
    city_salary = group_by_summary(data, "city", "salary")
    print(city_salary)

    print("\n===== 数值统计摘要 =====")
    summary = get_numeric_summary(data)
    print(summary)

    print("\n===== 数据列信息 =====")
    row_count, column_count, column_types = get_column_info(data)
    print("总行数：", row_count)
    print("总列数：", column_count)
    print("各列数据类型：")
    print(column_types)

    print("\n===== 数据结构信息 =====")
    data.info()

    print("\n===== 缺失值统计结果 =====")
    print(get_missing_values(data))

    print("\n===== 员工数据分析结果 =====")
    result = analyze_employees()

    for key, value in result.items():
        print(f"{key}：{value}")
