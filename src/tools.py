
from pathlib import Path

import pandas as pd


def load_csv(file_path=None):
    """读取 CSV 文件并返回 DataFrame。"""

    if file_path is None:
        file_path = (
            Path(__file__).resolve().parent.parent
            / "data"
            / "sample.csv"
        )

    df = pd.read_csv(file_path)
    return df


def get_average_salary(salaries):
    """计算平均工资。"""

    total = sum(salaries)
    number = len(salaries)
    average = total / number

    return average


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


def analyze_employees():
    """分析员工数据。"""

    df = load_csv()

    result = {
        "员工总人数": len(df),
        "平均年龄": round(df["age"].mean(), 2),
        "平均工资": round(get_average_salary(df["salary"]), 2),
        "各城市员工人数": df["city"].value_counts().to_dict(),
    }

    return result


if __name__ == "__main__":
    data = load_csv()



    print("\n===== 数值统计摘要 =====")
    summary = get_numeric_summary(data)
    print(summary)

    print("\n===== 数值统计摘要 =====")
    print(data.describe())
    print("\n===== 数据列信息 =====")
    row_count, column_count, column_types = get_column_info(data)
    print("总行数：", row_count)
    print("总列数：", column_count)
    print("各列数据类型：")
    print(column_types)

    print("\n===== 数据结构信息 =====")
    data.info()

    print("===== 员工原始数据 =====")
    print(data)
    print("\n===== 缺失值统计结果 =====")
    print(get_missing_values(data))
    print("\n===== 员工数据分析结果 =====")
    result = analyze_employees()

    for key, value in result.items():
        print(f"{key}：{value}")
# DataPilot: first Git practice