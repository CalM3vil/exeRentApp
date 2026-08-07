"""RAG 引擎：ChromaDB 向量召回 + 拼装 Prompt + 调用 LLM 回答。

流程：用户问题 -> 向量化 -> ChromaDB 召回 top-K 房源
     -> 房源文本拼入 prompt -> LLM 基于数据回答 -> {answer, houses}
"""

import json
import os
from pathlib import Path

import chromadb
from dotenv import load_dotenv

import embeddings

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
CHROMA_DIR = BASE_DIR / "chroma_db"
COLLECTION_NAME = "houses"
TOP_K = 3

_client = None


def get_client():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return _client


def _get_collection():
    return get_client().get_collection(COLLECTION_NAME)


def search(query: str, top_k: int = TOP_K) -> list[dict]:
    """向量召回与问题最相关的房源记录（含 distance 相似度）。"""
    q_emb = embeddings.get_embedding(query)
    result = _get_collection().query(
        query_embeddings=[q_emb],
        n_results=top_k,
        include=["metadatas", "documents", "distances"],
    )
    houses = []
    metadatas = result.get("metadatas") or [[]]
    distances = result.get("distances") or [[]]
    ids = result.get("ids") or [[]]
    for meta, dist, iid in zip(metadatas[0], distances[0], ids[0]):
        item = dict(meta or {})
        item["id"] = iid
        item["similarity"] = round(1 - float(dist), 4)
        houses.append(item)
    return houses


def _llm_answer(prompt: str) -> str | None:
    """调用 DeepSeek Chat，失败返回 None。"""
    try:
        from llm import make_client

        client, model = make_client()
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是专业的广州租房顾问，只依据提供的房源数据回答，简洁有条理。"},
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
        )
        return resp.choices[0].message.content
    except Exception as e:
        print(f"[rag_engine] LLM 调用失败，回退本地回答: {e}")
        return None


def _fallback_answer(query: str, houses: list[dict]) -> str:
    """无 LLM 时的本地模板回答。"""
    if not houses:
        return "很抱歉，目前数据库里没有找到匹配的房源，换个关键词试试？"
    lines = [f"根据数据库匹配到 {len(houses)} 套相关房源："]
    for i, h in enumerate(houses, 1):
        lines.append(
            f"{i}. {h.get('title', '')} · {h.get('region', '')}{h.get('landmark', '')} · "
            f"{h.get('category', '')} · {h.get('price', '')}元/月"
        )
    lines.append("以上为向量库召回结果，可点击右侧卡片查看详情。")
    return "\n".join(lines)


def chat(question: str, top_k: int = TOP_K) -> dict:
    """RAG 主流程：召回 + 回答。"""
    houses = search(question, top_k)

    context = "\n".join(
        [
            f"- {h.get('title', '')}（{h.get('region', '')}{h.get('landmark', '')}，"
            f"{h.get('category', '')}，{h.get('price', '')}元/月，{h.get('area_sqm', '')}㎡，"
            f"{h.get('bedrooms', '')}室{h.get('living_room', '')}厅，"
            f"标签：{h.get('tags', '') or h.get('category', '')}，描述：{h.get('description', '')}）"
            for h in houses
        ]
    )
    prompt = f"""以下是向量数据库召回的广州房源信息：
{context}

用户问题：{question}
请基于以上房源给出针对性推荐，说明价格、区域与特点。若召回内容与问题无关，请如实说明。
"""

    answer = _llm_answer(prompt)
    if answer is None:
        answer = _fallback_answer(question, houses)

    return {"answer": answer, "houses": houses, "house_ids": [h["id"] for h in houses]}


if __name__ == "__main__":
    import sys

    q = sys.argv[1] if len(sys.argv) > 1 else "天河区5000元以内的两居室"
    print(json.dumps(chat(q), ensure_ascii=False, indent=2))
