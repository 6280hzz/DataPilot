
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


def analyze_employees():
    """分析员工数据。"""

    df = load_csv()

    result = {
        "员工总人数": len(df),
        "平均年龄": round(df["age"].mean(), 2),
        "平均工资": round(df["salary"].mean(), 2),
        "各城市员工人数": df["city"].value_counts().to_dict(),
    }

    return result


if __name__ == "__main__":
    data = load_csv()

    print("===== 员工原始数据 =====")
    print(data)

    print("\n===== 员工数据分析结果 =====")
    result = analyze_employees()

    for key, value in result.items():
        print(f"{key}：{value}")
# DataPilot: first Git practice