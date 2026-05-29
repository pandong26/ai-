"""知识库存储"""
from __future__ import annotations

from typing import Any


class KnowledgeStore:
    """知识库存储

    管理客服知识库和产品知识库。
    第一版使用简单的内存存储，后续可扩展为向量数据库。
    """

    def __init__(self) -> None:
        self._docs: dict[str, dict[str, Any]] = {}

    def add(self, doc_id: str, content: str, metadata: dict[str, Any] | None = None) -> None:
        """添加知识文档"""
        self._docs[doc_id] = {
            "content": content,
            "metadata": metadata or {},
        }

    def get(self, doc_id: str) -> dict[str, Any] | None:
        return self._docs.get(doc_id)

    def search(self, query: str, top_k: int = 3) -> list[dict[str, Any]]:
        """简单关键词搜索（第一版）"""
        results = []
        query_lower = query.lower()
        for doc_id, doc in self._docs.items():
            content = doc["content"].lower()
            # 简单关键词匹配
            score = sum(1 for word in query_lower.split() if word in content)
            if score > 0:
                results.append({
                    "doc_id": doc_id,
                    "content": doc["content"],
                    "metadata": doc["metadata"],
                    "score": score,
                })
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def remove(self, doc_id: str) -> bool:
        if doc_id in self._docs:
            del self._docs[doc_id]
            return True
        return False

    def clear(self) -> None:
        self._docs.clear()

    @property
    def count(self) -> int:
        return len(self._docs)
