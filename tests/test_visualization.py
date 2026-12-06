
import pandas as pd
import pytest

from src.tools import (
    plot_bar_chart,
    plot_line_chart,
    plot_scatter_chart,
)


@pytest.fixture
def sample_df():
    """创建用于绘图测试的示例数据。"""

    return pd.DataFrame({
        "name": ["张三", "李四", "王五"],
        "age": [18, 19, 20],
        "score": [85, 92, 78],
    })


@pytest.mark.parametrize(
    ("plot_func", "x_column", "y_column"),
    [
        (plot_bar_chart, "name", "score"),
        (plot_line_chart, "age", "score"),
        (plot_scatter_chart, "age", "score"),
    ],
)
def test_plot_creates_file(
    tmp_path, sample_df, plot_func, x_column, y_column
):
    """三种绘图工具都应该成功生成图片文件。"""

    output_path = tmp_path / "chart.png"

    result = plot_func(
        sample_df,
        x_column,
        y_column,
        str(output_path),
    )

    assert result == str(output_path)
    assert output_path.exists()
    assert output_path.stat().st_size > 0


@pytest.mark.parametrize(
    "plot_func",
    [
        plot_bar_chart,
        plot_line_chart,
        plot_scatter_chart,
    ],
)
def test_plot_missing_column_returns_none(
    sample_df, plot_func, tmp_path
):
    """指定不存在的列时，绘图工具应该返回 None。"""

    output_path = tmp_path / "invalid.png"

    result = plot_func(
        sample_df,
        "missing_column",
        "score",
        str(output_path),
    )

    assert result is None
    assert not output_path.exists()
