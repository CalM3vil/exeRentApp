"""向量化模块：为 RAG 提供文本 -> 向量 的能力。

优先使用远程 OpenAI 兼容 Embedding API（可通过 .env 配置）；
未配置或调用失败时，回退到本地“哈希词袋”向量（离线可运行，演示用）。
"""

import hashlib
import math
import os
import re

from dotenv import load_dotenv

load_dotenv()

DIM = 512
_TOKEN_RE = re.compile(r"[\u4e00-\u9fff]+|[a-zA-Z0-9]+")
_STOP = {"的", "了", "一", "在", "有", "与", "及", "等", "之", "是", "和"}


def _local_embed(text: str) -> list[float]:
    """本地向量（512 维，L2 归一化）：中文词元 + 字级 bigram，能捕捉部分匹配。"""
    vec = [0.0] * DIM
    pieces = [p for p in _TOKEN_RE.findall(text.lower()) if p]
    if not pieces:
        return vec

    def _add(tok: str, weight: float):
        if tok in _STOP:
            return
        h = int(hashlib.md5(tok.encode("utf-8")).hexdigest(), 16)
        vec[h % DIM] += weight

    for piece in pieces:
        _add(piece, 1.5)
        if piece.isascii() is False and len(piece) >= 2:
            for i in range(len(piece) - 1):
                _add(piece[i:i + 2], 0.6)
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def _remote_embed(text: str) -> list[float] | None:
    """远程 OpenAI 兼容 Embedding，失败返回 None。"""
    base = os.getenv("EMBEDDING_BASE_URL")
    key = os.getenv("EMBEDDING_API_KEY") or os.getenv("DEEPSEEK_API_KEY")
    model = os.getenv("EMBEDDING_MODEL")
    if not (base and key and model):
        return None
    try:
        from openai import OpenAI

        client = OpenAI(api_key=key, base_url=base)
        resp = client.embeddings.create(model=model, input=text)
        return resp.data[0].embedding
    except Exception:
        return None


def get_embedding(text: str) -> list[float]:
    """文本 -> 向量。远程优先，失败回退本地。"""
    remote = _remote_embed(text)
    if remote:
        return remote
    return _local_embed(text)
