"""Build the vector index from documents in the knowledge folder.

Usage:
    python -m scripts.ingest

Reads every .md / .txt file under KNOWLEDGE_DIR, chunks it, embeds the chunks,
and (re)creates the Qdrant collection. Idempotent: run it again to rebuild.
"""

from __future__ import annotations

import sys

from src import embeddings
from src.chunking import Chunk, chunk_markdown
from src.config import settings
from src.vector_store import VectorStore

SUPPORTED = {".md", ".txt", ".markdown"}


def load_chunks() -> list[Chunk]:
    chunks: list[Chunk] = []
    files = sorted(p for p in settings.knowledge_dir.rglob("*") if p.suffix.lower() in SUPPORTED)
    if not files:
        sys.exit(f"No .md/.txt files found in {settings.knowledge_dir.resolve()}")
    for path in files:
        text = path.read_text(encoding="utf-8")
        rel = str(path.relative_to(settings.knowledge_dir))
        file_chunks = chunk_markdown(text, source=rel)
        print(f"  {rel}: {len(file_chunks)} chunks")
        chunks.extend(file_chunks)
    return chunks


def main() -> None:
    print(f"Loading documents from {settings.knowledge_dir.resolve()} ...")
    chunks = load_chunks()
    print(f"Total: {len(chunks)} chunks. Embedding with {settings.embedding_model} ...")

    vectors = embeddings.encode([c.text for c in chunks])
    payloads = [{"text": c.text, "source": c.source, "title": c.title} for c in chunks]

    store = VectorStore()
    store.recreate(dim=embeddings.embedding_dim())
    # Upsert in batches to keep requests small.
    batch = 128
    for i in range(0, len(vectors), batch):
        store.upsert(vectors[i : i + batch], payloads[i : i + batch])
    print(f"✅ Indexed {len(chunks)} chunks into '{settings.qdrant_collection}'.")


if __name__ == "__main__":
    main()
