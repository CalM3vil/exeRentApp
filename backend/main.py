"""FastAPI 入口：房源查询 + 房源详情 + AI 聊天（RAG）。

启动：uvicorn main:app --reload
"""

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import rag_engine

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
HOUSES_PATH = BASE_DIR / "houses.json"

app = FastAPI(title="rent-app 房屋租赁展示 API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR = PROJECT_DIR / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

with HOUSES_PATH.open(encoding="utf-8") as f:
    HOUSES = json.load(f)
HOUSE_INDEX = {h["id"]: h for h in HOUSES}


class ChatRequest(BaseModel):
    question: str


@app.get("/api/houses")
def list_houses(category: str = "", keyword: str = ""):
    """首页列表：可按金刚位分类 / 关键词过滤。"""
    items = HOUSES
    if category:
        items = [h for h in items if category in (h.get("category") or "")]
    if keyword:
        kw = keyword.strip().lower()
        items = [
            h for h in items
            if kw in (h.get("title") or "").lower()
            or kw in (h.get("region") or "").lower()
            or kw in (h.get("landmark") or "").lower()
            or kw in (" ".join(h.get("tags") or [])).lower()
        ]
    return {"total": len(items), "items": items}


@app.get("/api/houses/{house_id}")
def get_house(house_id: str):
    house = HOUSE_INDEX.get(house_id)
    if not house:
        return {"error": "房源不存在"}, 404
    return house


@app.post("/api/chat")
def chat(req: ChatRequest):
    """AI 聊天：问题 -> RAG 召回 -> LLM 回答 -> {answer, houses}"""
    question = (req.question or "").strip()
    if not question:
        return {"answer": "请先输入您的问题～", "houses": [], "house_ids": []}
    return rag_engine.chat(question)


@app.get("/")
def root():
    return {"app": "rent-app", "docs": "/docs", "endpoints": ["/api/houses", "/api/houses/{id}", "/api/chat"]}
