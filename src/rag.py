"""The RAG pipeline: retrieve relevant chunks, then answer grounded in them."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

from . import embeddings, llm
from .config import settings
from .vector_store import Hit, VectorStore

SYSTEM_PROMPT = """You are a helpful assistant that answers questions using ONLY the \
provided context from a knowledge base.

Rules:
- Answer strictly from the context below. Do not use outside knowledge.
- If the answer is not in the context, say you don't have that information \
and suggest rephrasing. Never invent facts.
- Be concise and clear. Answer in the same language as the question.
- Do not mention "context" or "documents" in your answer — just answer naturally."""


@dataclass
class Answer:
    text: str
    sources: list[str]


def _build_user_prompt(question: str, hits: list[Hit]) -> str:
    blocks = []
    for i, h in enumerate(hits, 1):
        label = h.title or h.source
        blocks.append(f"[{i}] ({label})\n{h.text}")
    context = "\n\n".join(blocks)
    return f"Context:\n{context}\n\nQuestion: {question}"


class RAGPipeline:
    def __init__(self) -> None:
        self.store = VectorStore()

    async def retrieve(self, question: str) -> list[Hit]:
        vector = await asyncio.to_thread(embeddings.encode_one, question)
        hits = await asyncio.to_thread(self.store.search, vector, settings.top_k)
        return [h for h in hits if h.score >= settings.min_score]

    async def answer(self, question: str) -> Answer:
        hits = await self.retrieve(question)
        if not hits:
            return Answer(
                text="I couldn't find anything about that in the knowledge base. "
                "Try rephrasing your question.",
                sources=[],
            )
        text = await llm.complete(SYSTEM_PROMPT, _build_user_prompt(question, hits))
        # Unique sources, preserving order.
        seen: dict[str, None] = {}
        for h in hits:
            seen.setdefault(h.source, None)
        return Answer(text=text, sources=list(seen))
