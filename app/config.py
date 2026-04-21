"""
应用配置模块：从环境变量 / .env 加载配置，禁止在代码中写死 API Key。

说明（硅基流动等 OpenAI 兼容接口）：
- BaseSettings 会把字段名转为大写环境变量（如 openai_model → OPENAI_MODEL）；有默认值仅代表「未设置 env 时的兜底」，仍可从 .env 读取。
- 环境变量名必须是 OPENAI_API_KEY、OPENAI_BASE_URL（与代码字段 openai_api_key 对应）。
- 系统环境变量优先级高于 .env：若终端里 export 过 OPENAI_API_KEY=test，会覆盖 .env 里的真 Key。
- .env 固定从「后端项目根目录」（与 app 目录同级）读取，避免在别的目录启动 uvicorn 时读不到配置。
"""

from functools import lru_cache
from pathlib import Path
from typing import List, Optional

from pydantic_settings import BaseSettings, SettingsConfigDict

# SalesAssistant-Backend/.env（与 app/ 同级）；Docker / 云托管可无此文件，仅依赖环境变量
_ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
_SETTINGS_KWARGS = {"extra": "ignore"}
if _ENV_PATH.is_file():
    _SETTINGS_KWARGS["env_file"] = str(_ENV_PATH)
    _SETTINGS_KWARGS["env_file_encoding"] = "utf-8"


class Settings(BaseSettings):
    """全局配置，字段与 .env 中的变量名对应（大写）。"""

    model_config = SettingsConfigDict(**_SETTINGS_KWARGS)

    # OpenAI SDK 兼容：硅基流动填 OPENAI_BASE_URL=https://api.siliconflow.cn/v1
    openai_api_key: str
    openai_base_url: Optional[str] = None
    # 对应环境变量 OPENAI_MODEL；.env 或系统环境里若设置了则优先使用，此处仅为「未配置时的默认值」，不是写死不可改
    openai_model: str = "deepseek-ai/DeepSeek-V3.2"

    # 服务
    host: str = "0.0.0.0"
    port: int = 8000

    # CORS：逗号分隔；若为 * 则开发期放开
    cors_origins: str = "*"


@lru_cache
def get_settings() -> Settings:
    """单例式获取配置，避免重复解析 .env。"""
    return Settings()


def parse_cors_origins(raw: str) -> List[str]:
    """
    将 CORS_ORIGINS 字符串解析为列表。
    - '*' -> ["*"]
    - 'http://a.com,http://b.com' -> 两个源
    """
    raw = raw.strip()
    if raw == "*":
        return ["*"]
    return [x.strip() for x in raw.split(",") if x.strip()]
