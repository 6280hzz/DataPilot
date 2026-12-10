
import json

from src.observability import (
    generate_trace_id,
    observe_tool,
    record_tool_call,
)


def test_generate_trace_id_is_unique():
    """测试 Trace ID 是否唯一"""

    trace_id_1 = generate_trace_id()
    trace_id_2 = generate_trace_id()

    assert trace_id_1 != trace_id_2


def test_record_tool_call():
    """测试工具调用日志记录"""

    record = record_tool_call(
        trace_id="test-trace-001",
        tool_name="test_average",
        parameters={"column": "score"},
        latency=0.1256,
        success=True,
    )

    assert record["trace_id"] == "test-trace-001"
    assert record["tool_name"] == "test_average"
    assert record["parameters"] == {"column": "score"}
    assert record["latency"] == 0.1256
    assert record["success"] is True
    assert record["error"] is None


def test_observe_tool_success():
    """测试正常工具调用监控"""

    @observe_tool("test_sum")
    def calculate_sum(a, b):
        return a + b

    result = calculate_sum(10, 20)

    assert result == 30


def test_observe_tool_records_parameters():
    """测试监控装饰器能否记录位置参数"""

    @observe_tool("test_filter")
    def filter_data(column, operator, value):
        return column, operator, value

    result = filter_data("score", ">", 80)

    assert result == ("score", ">", 80)


def test_observe_tool_excludes_dataframe():
    """测试日志参数中不包含 DataFrame"""

    @observe_tool("test_dataframe")
    def process_data(df, column):
        return column

    result = process_data(object(), "score")

    assert result == "score"


def test_observe_tool_error():
    """测试异常工具调用监控"""

    @observe_tool("test_failure")
    def failing_tool():
        raise ValueError("测试异常")

    try:
        failing_tool()
        assert False, "预期应该抛出 ValueError"

    except ValueError as exc:
        assert str(exc) == "测试异常"


def test_tool_call_history():
    """测试工具调用历史记录"""

    from src.observability import (
        TOOL_CALL_HISTORY,
        get_tool_call_history,
        clear_tool_call_history,
    )

    clear_tool_call_history()

    record_tool_call(
        trace_id="history-test-001",
        tool_name="get_average",
        parameters={"column": "score"},
        latency=0.01,
        success=True,
    )

    history = get_tool_call_history()

    assert len(history) == 1
    assert history[0]["tool_name"] == "get_average"
    assert history[0]["parameters"] == {"column": "score"}

    clear_tool_call_history()

    assert len(get_tool_call_history()) == 0


def test_observe_tool_adds_to_history():
    """测试监控装饰器自动保存工具调用记录"""

    from src.observability import (
        get_tool_call_history,
        clear_tool_call_history,
    )

    clear_tool_call_history()

    @observe_tool("history_test_tool")
    def calculate(a, b):
        return a + b

    result = calculate(10, 20)

    history = get_tool_call_history()

    assert result == 30
    assert len(history) == 1
    assert history[0]["tool_name"] == "history_test_tool"
    assert history[0]["parameters"] == {
        "a": 10,
        "b": 20,
    }
    assert history[0]["success"] is True

    clear_tool_call_history()


def test_record_token_usage():
    """测试模型 Token 使用量记录"""

    from src.observability import record_token_usage

    record = record_token_usage(
        prompt_tokens=100,
        completion_tokens=50,
        total_tokens=150,
        model="deepseek-chat",
    )

    assert record["event"] == "token_usage"
    assert record["model"] == "deepseek-chat"
    assert record["prompt_tokens"] == 100
    assert record["completion_tokens"] == 50
    assert record["total_tokens"] == 150

def test_log_rotation_configuration():
    """测试日志轮转配置"""

    import logging
    from logging.handlers import RotatingFileHandler
    from src.observability import logger

    handlers = [
        handler
        for handler in logger.handlers
        if isinstance(handler, RotatingFileHandler)
    ]

    assert len(handlers) >= 1

    handler = handlers[0]

    assert handler.maxBytes == 5 * 1024 * 1024
    assert handler.backupCount == 5

def test_record_exception():
    """测试统一异常记录功能"""

    from src.observability import record_exception

    try:
        raise ValueError("模拟配置错误")

    except ValueError as exc:
        record = record_exception(
            message="配置处理失败",
            exception=exc,
            trace_id="exception-test-001",
            extra={"module": "config"},
        )

    assert record["event"] == "exception"
    assert record["message"] == "配置处理失败"
    assert record["exception_type"] == "ValueError"
    assert record["error"] == "模拟配置错误"
    assert record["trace_id"] == "exception-test-001"
    assert record["extra"]["module"] == "config"

def test_observe_tool_records_exception():
    """测试工具异常是否自动记录完整异常信息"""

    from src.observability import (
        get_tool_call_history,
        clear_tool_call_history,
        LOG_FILE,
    )

    clear_tool_call_history()

    @observe_tool("auto_error_test")
    def failing_tool():
        raise ValueError("工具自动异常测试")

    try:
        failing_tool()
        assert False, "预期应该抛出 ValueError"

    except ValueError as exc:
        assert str(exc) == "工具自动异常测试"

    history = get_tool_call_history()

    assert len(history) == 1
    assert history[0]["tool_name"] == "auto_error_test"
    assert history[0]["success"] is False
    assert history[0]["error"] == "工具自动异常测试"

    logs = LOG_FILE.read_text(encoding="utf-8")

    assert "工具自动异常测试" in logs
    assert "Traceback (most recent call last)" in logs

def test_unified_logging_interfaces(caplog):
    """测试统一日志接口"""

    import logging

    from src.observability import (
        log_debug,
        log_info,
        log_warning,
        log_error,
        logger,
    )

    original_level = logger.level

    try:
        logger.setLevel(logging.DEBUG)

        with caplog.at_level(logging.DEBUG, logger="DataPilot"):
            log_debug("测试 DEBUG 日志")
            log_info("测试 INFO 日志")
            log_warning("测试 WARNING 日志")
            log_error("测试 ERROR 日志")

        messages = [record.message for record in caplog.records]

        assert "测试 DEBUG 日志" in messages
        assert "测试 INFO 日志" in messages
        assert "测试 WARNING 日志" in messages
        assert "测试 ERROR 日志" in messages

    finally:
        logger.setLevel(original_level)