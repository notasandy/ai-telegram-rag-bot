"""Thin wrapper around a sentence-transformers model.

The model is loaded once and reused. `encode` is sync (CPU-bound); callers in
async code should wrap it with `asyncio.to_thread` to avoid blocking the loop.
"""

from __future__ import annotations

from functools import lru_cache

from sentence_transformers import SentenceTransformer

from .config import settings


@lru_cache(maxsize=1)
def _model() -> SentenceTransformer:
    return SentenceTransformer(settings.embedding_model)


def embedding_dim() -> int:
    return _model().get_sentence_embedding_dimension()


def encode(texts: list[str]) -> list[list[float]]:
    vectors = _model().encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return [v.tolist() for v in vectors]


def encode_one(text: str) -> list[float]:
    return encode([text])[0]
