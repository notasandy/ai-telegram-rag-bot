"""Qdrant-backed vector store: create collection, upsert chunks, search."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from .config import settings


@dataclass
class Hit:
    text: str
    source: str
    title: str
    score: float


class VectorStore:
    def __init__(self) -> None:
        self.client = QdrantClient(url=settings.qdrant_url)
        self.collection = settings.qdrant_collection

    def recreate(self, dim: int) -> None:
        """(Re)create an empty collection sized for the embedding model."""
        self.client.recreate_collection(
            collection_name=self.collection,
            vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
        )

    def upsert(self, vectors: list[list[float]], payloads: list[dict]) -> None:
        points = [
            PointStruct(id=str(uuid.uuid4()), vector=v, payload=p)
            for v, p in zip(vectors, payloads, strict=True)
        ]
        self.client.upsert(collection_name=self.collection, points=points)

    def search(self, vector: list[float], top_k: int) -> list[Hit]:
        results = self.client.search(
            collection_name=self.collection,
            query_vector=vector,
            limit=top_k,
            with_payload=True,
        )
        return [
            Hit(
                text=r.payload.get("text", ""),
                source=r.payload.get("source", "?"),
                title=r.payload.get("title", ""),
                score=r.score,
            )
            for r in results
        ]

    def is_ready(self) -> bool:
        try:
            return self.client.collection_exists(self.collection)
        except Exception:
            return False
