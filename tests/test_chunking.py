from src.chunking import chunk_markdown


def test_splits_on_headers():
    text = "# Intro\nHello world.\n\n## Pricing\nIt costs five dollars."
    chunks = chunk_markdown(text, source="doc.md")
    titles = {c.title for c in chunks}
    assert "Intro" in titles
    assert "Pricing" in titles
    assert all(c.source == "doc.md" for c in chunks)


def test_handles_no_headers():
    chunks = chunk_markdown("Just a plain paragraph with no headers.", source="plain.txt")
    assert len(chunks) == 1
    assert chunks[0].source == "plain.txt"


def test_long_section_is_windowed():
    body = "## Big\n" + " ".join(f"word{i}" for i in range(600))
    chunks = chunk_markdown(body, source="big.md", max_words=220, overlap=40)
    assert len(chunks) > 1
    assert all(len(c.text.split()) <= 221 for c in chunks)


def test_empty_input_yields_nothing():
    assert chunk_markdown("   ", source="empty.md") == []
