from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str
    platform_url: str
    proxyapi_base_url: str | None
    proxyapi_key: str | None
    proxyapi_model: str | None
    proxyapi_timeout: float


def load_settings(default_platform_url: str) -> Settings:
    telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not telegram_bot_token:
        raise RuntimeError("Environment variable TELEGRAM_BOT_TOKEN is required.")

    platform_url = os.getenv("PLATFORM_URL", default_platform_url).strip() or default_platform_url
    proxyapi_base_url = (
        _clean_env("PROXYAPI_BASE_URL")
        or _clean_env("PROXY_API_BASE_URL")
        or "https://api.proxyapi.ru/openai/v1"
    )
    proxyapi_key = _clean_env("PROXYAPI_KEY") or _clean_env("PROXY_API_KEY")
    proxyapi_model = _clean_env("PROXYAPI_MODEL") or _clean_env("PROXY_API_MODEL") or "gpt-4o-mini"

    try:
        proxyapi_timeout = float(os.getenv("PROXYAPI_TIMEOUT", os.getenv("PROXY_API_TIMEOUT", "45")))
    except ValueError as error:
        raise RuntimeError("Environment variable PROXYAPI_TIMEOUT must be numeric.") from error

    return Settings(
        telegram_bot_token=telegram_bot_token,
        platform_url=platform_url,
        proxyapi_base_url=proxyapi_base_url,
        proxyapi_key=proxyapi_key,
        proxyapi_model=proxyapi_model,
        proxyapi_timeout=proxyapi_timeout,
    )


def _clean_env(name: str) -> str | None:
    value = os.getenv(name, "").strip()
    return value or None
