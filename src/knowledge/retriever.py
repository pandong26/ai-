"""知识检索器"""
from __future__ import annotations

from typing import Any

from .store import KnowledgeStore


class KnowledgeRetriever:
    """知识检索器

    从知识库中检索与买家问题相关的知识。
    支持产品知识和客服知识两个维度。
    """

    def __init__(
        self,
        product_store: KnowledgeStore | None = None,
        service_store: KnowledgeStore | None = None,
    ) -> None:
        self.product_store = product_store or KnowledgeStore()
        self.service_store = service_store or KnowledgeStore()

    def retrieve(self, query: str, top_k: int = 3) -> dict[str, Any]:
        """检索相关知识"""
        product_results = self.product_store.search(query, top_k=top_k)
        service_results = self.service_store.search(query, top_k=top_k)

        return {
            "product_info": self._format_results(product_results),
            "knowledge_context": self._format_results(service_results),
        }

    def _format_results(self, results: list[dict[str, Any]]) -> str:
        if not results:
            return ""
        parts = []
        for r in results:
            parts.append(r["content"])
        return "\n---\n".join(parts)
