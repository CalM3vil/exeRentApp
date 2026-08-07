"""LLM 客户端工厂：规避环境里 httpx 不支持的代理 scheme（如 socks://）。

DeepSeek 是国内 API，通常无需代理；这里只使用 http/https 代理，
其余代理环境变量（ALL_PROXY 等）一律忽略，避免 openai SDK 初始化报错。
"""

import os

import httpx
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

BASE_URL = "https://api.deepseek.com"


def _pick_http_proxy() -> str | None:
    for name in ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy"):
        url = os.getenv(name)
        if url and url.startswith(("http://", "https://")):
            return url
    return None


def make_client(model: str | None = None) -> tuple[OpenAI, str]:
    """返回 (OpenAI 客户端, 模型名)。"""
    api_key = os.getenv("DEEPSEEK_API_KEY")
    proxy = _pick_http_proxy()
    http_client = httpx.Client(proxy=proxy, trust_env=False)
    client = OpenAI(api_key=api_key or "sk-no-key", base_url=BASE_URL, http_client=http_client)
    model = model or os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash")
    return client, model
