
import os

from pathlib import Path
from dotenv import load_dotenv


# ==============================
# 1. 加载环境变量
# ==============================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(ENV_FILE)


# ==============================
# 2. 模型配置
# ==============================

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

DEEPSEEK_MODEL = os.getenv(
    "DEEPSEEK_MODEL",
    "deepseek-flash"
)

DEEPSEEK_BASE_URL = os.getenv(
    "DEEPSEEK_BASE_URL",
    "https://api.deepseek.com"
)


# ==============================
# 3. 配置校验
# ==============================


def validate_config():
    """检查必要的环境配置是否完整。"""

    if not DEEPSEEK_API_KEY or not DEEPSEEK_API_KEY.strip():
        raise ValueError(
            "缺少 DEEPSEEK_API_KEY，请检查项目根目录下的 .env 文件。"
        )

    if DEEPSEEK_API_KEY.strip() == "your_api_key_here":
        raise ValueError(
            "DEEPSEEK_API_KEY 仍为示例占位符，请填写真实 API Key。"
        )

    if not DEEPSEEK_MODEL or not DEEPSEEK_MODEL.strip():
        raise ValueError("DEEPSEEK_MODEL 不能为空。")

    if not DEEPSEEK_BASE_URL or not DEEPSEEK_BASE_URL.strip():
        raise ValueError("DEEPSEEK_BASE_URL 不能为空。")
