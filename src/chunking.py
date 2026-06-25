"""Header-aware markdown chunking with paragraph-level overlap.

Splits documents on H1/H2 headers first (keeps semantic sections together),
then splits any oversized section into word-bounded windows with overlap so
context is never cut mid-thought.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_HEADER_RE = re.compile(r"^(#{1,2})\s+(.*)$", re.MULTILINE)


@dataclass
class Chunk:
    text: str
    source: str
    title: str


def _split_long(text: str, max_words: int, overlap: int) -> list[str]:
    words = text.split()
    if len(words) <= max_words:
        return [text]
    out: list[str] = []
    step = max_words - overlap
    for start in range(0, len(words), step):
        window = words[start : start + max_words]
        if window:
            out.append(" ".join(window))
        if start + max_words >= len(words):
            break
    return out


def chunk_markdown(
    text: str,
    source: str,
    *,
    max_words: int = 220,
    overlap: int = 40,
) -> list[Chunk]:
    """Turn one document into a list of retrieval-sized chunks."""
    matches = list(_HEADER_RE.finditer(text))
    sections: list[tuple[str, str]] = []

    if not matches:
        sections.append((source, text.strip()))
    else:
        # Preamble before the first header.
        if matches[0].start() > 0:
            pre = text[: matches[0].start()].strip()
            if pre:
                sections.append((source, pre))
        for i, m in enumerate(matches):
            title = m.group(2).strip()
            body_start = m.end()
            body_end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            body = text[body_start:body_end].strip()
            if body:
                sections.append((title, f"{title}\n{body}"))

    chunks: list[Chunk] = []
    for title, body in sections:
        for piece in _split_long(body, max_words, overlap):
            piece = piece.strip()
            if piece:
                chunks.append(Chunk(text=piece, source=source, title=title))
    return chunks
