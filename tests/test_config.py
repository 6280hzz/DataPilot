
import pytest

from src import config


def test_valid_config(monkeypatch):
    """正常配置应该通过校验。"""

    monkeypatch.setattr(
        config, "DEEPSEEK_API_KEY", "test_api_key"
    )
    monkeypatch.setattr(
        config, "DEEPSEEK_MODEL", "deepseek-flash"
    )
    monkeypatch.setattr(
        config, "DEEPSEEK_BASE_URL", "https://api.deepseek.com"
    )

    config.validate_config()


def test_missing_api_key(monkeypatch):
    """缺少 API Key 应该报错。"""

    monkeypatch.setattr(config, "DEEPSEEK_API_KEY", None)

    with pytest.raises(ValueError, match="DEEPSEEK_API_KEY"):
        config.validate_config()


def test_placeholder_api_key(monkeypatch):
    """使用示例占位符应该报错。"""

    monkeypatch.setattr(
        config, "DEEPSEEK_API_KEY", "your_api_key_here"
    )

    with pytest.raises(ValueError, match="占位符"):
        config.validate_config()


def test_missing_model(monkeypatch):
    """模型名称为空应该报错。"""

    monkeypatch.setattr(config, "DEEPSEEK_MODEL", "")

    with pytest.raises(ValueError, match="DEEPSEEK_MODEL"):
        config.validate_config()


def test_missing_base_url(monkeypatch):
    """API 地址为空应该报错。"""

    monkeypatch.setattr(config, "DEEPSEEK_BASE_URL", "")

    with pytest.raises(ValueError, match="DEEPSEEK_BASE_URL"):
        config.validate_config()


def test_whitespace_api_key(monkeypatch):
    """API Key 只有空格时应该报错。"""

    monkeypatch.setattr(config, "DEEPSEEK_API_KEY", "   ")

    with pytest.raises(ValueError, match="DEEPSEEK_API_KEY"):
        config.validate_config()


def test_whitespace_model(monkeypatch):
    """模型名称只有空格时应该报错。"""

    monkeypatch.setattr(config, "DEEPSEEK_MODEL", "   ")

    with pytest.raises(ValueError, match="DEEPSEEK_MODEL"):
        config.validate_config()


def test_whitespace_base_url(monkeypatch):
    """API 地址只有空格时应该报错。"""

    monkeypatch.setattr(config, "DEEPSEEK_BASE_URL", "   ")

    with pytest.raises(ValueError, match="DEEPSEEK_BASE_URL"):
        config.validate_config()
