import json
import logging
import time
import uuid
import inspect

from datetime import datetime
from functools import wraps
from pathlib import Path
from logging.handlers import RotatingFileHandler


# ==============================
# 1. 日志配置
# ==============================

LOG_DIR = Path("reports")
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "agent.log"

logger = logging.getLogger("DataPilot")
logger.setLevel(logging.INFO)

if not logger.handlers:
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


# ==============================
# 工具调用历史（供 Evaluation 使用）
# ==============================

TOOL_CALL_HISTORY = []


def get_tool_call_history():
    """获取当前会话的工具调用记录"""

    return TOOL_CALL_HISTORY.copy()


def clear_tool_call_history():
    """清空工具调用历史"""

    TOOL_CALL_HISTORY.clear()


# ==============================
# 2. Trace ID
# ==============================

def generate_trace_id():
    """生成唯一的任务追踪 ID"""

    return str(uuid.uuid4())


# ==============================
# 3. 工具调用记录
# ==============================

def record_tool_call(
    trace_id,
    tool_name,
    parameters,
    latency,
    success,
    error=None
):
    """记录一次 Agent 工具调用"""

    record = {
        "timestamp": datetime.now().isoformat(),
        "trace_id": trace_id,
        "tool_name": tool_name,
        "parameters": parameters,
        "latency": round(latency, 4),
        "success": success,
        "error": str(error) if error else None,
    }

    # 保存到内存，供 Evaluation 模块读取
    TOOL_CALL_HISTORY.append(record)

    # 同时写入日志文件
    logger.info(
        json.dumps(record, ensure_ascii=False)
    )

    return record



# ==============================
# 4. Token 使用量记录
# ==============================

def record_token_usage(
    prompt_tokens,
    completion_tokens,
    total_tokens,
    model
):
    """记录大语言模型 Token 使用量"""

    record = {
        "timestamp": datetime.now().isoformat(),
        "event": "token_usage",
        "model": model,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
    }

    logger.info(
        json.dumps(record, ensure_ascii=False)
    )

    return record


# ==============================
# 5. 统一异常日志记录
# ==============================

def record_exception(
    message,
    exception,
    trace_id=None,
    extra=None
):
    """统一记录异常信息和完整堆栈。"""

    record = {
        "timestamp": datetime.now().isoformat(),
        "event": "exception",
        "message": message,
        "exception_type": type(exception).__name__,
        "error": str(exception),
        "trace_id": trace_id,
        "extra": extra or {},
    }

    logger.error(
        json.dumps(record, ensure_ascii=False),
        exc_info=(
            type(exception),
            exception,
            exception.__traceback__
        )
    )

    return record


# ==============================
# 6. 统一日志接口
# ==============================

def log_debug(message, extra=None):
    """记录调试信息"""

    logger.debug(
        message,
        extra=extra
    )


def log_info(message, extra=None):
    """记录普通运行信息"""

    logger.info(
        message,
        extra=extra
    )


def log_warning(message, extra=None):
    """记录警告信息"""

    logger.warning(
        message,
        extra=extra
    )


def log_error(message, extra=None):
    """记录错误信息"""

    logger.error(
        message,
        extra=extra
    )


# ==============================
# 4. 工具调用监控装饰器
# ==============================

def observe_tool(tool_name):
    """自动记录工具参数、执行时间、状态和异常"""

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            trace_id = generate_trace_id()
            start_time = time.perf_counter()

            success = False
            error = None

            # 自动获取工具函数的参数名称和值
            try:
                bound_arguments = inspect.signature(func).bind_partial(
                    *args,
                    **kwargs
                )

                parameters = {
                    key: value
                    for key, value in bound_arguments.arguments.items()
                    if key != "df"
                }

            except (TypeError, ValueError):
                parameters = {}

            try:
                result = func(*args, **kwargs)
                success = True
                return result

            except Exception as exc:
                error = exc

                record_exception(
                    message=f"工具执行失败：{tool_name}",
                    exception=exc,
                    trace_id=trace_id,
                    extra={
                        "tool_name": tool_name,
                        "parameters": parameters,
                    },
                )

                raise

            finally:
                latency = time.perf_counter() - start_time

                record_tool_call(
                    trace_id=trace_id,
                    tool_name=tool_name,
                    parameters=parameters,
                    latency=latency,
                    success=success,
                    error=error
                )

        return wrapper

    return decorator


# ==============================
# 5. 读取日志
# ==============================

def read_logs():
    """读取 Agent 日志"""

    if not LOG_FILE.exists():
        return []

    records = []

    with LOG_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            records.append(line.strip())

    return records


# ==============================
# 6. 测试可观测性模块
# ==============================

if __name__ == "__main__":

    @observe_tool("test_average")
    def calculate_average(values):
        return sum(values) / len(values)

    @observe_tool("test_error")
    def trigger_error():
        raise ValueError("模拟工具执行失败")

    print("===== 正常工具调用 =====")

    result = calculate_average([80, 90, 100])
    print("计算结果：", result)

    print("\n===== 异常工具调用 =====")

    try:
        trigger_error()
    except ValueError as exc:
        print("捕获异常：", exc)

    print("\n===== Agent 日志 =====")

    for log in read_logs():
        print(log)
