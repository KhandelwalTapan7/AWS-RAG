from app.rag.chunking import chunk_text


def test_chunk_text_respects_size_roughly():
    pages = [(1, "Sentence one. Sentence two. Sentence three. " * 20)]
    chunks = chunk_text(pages, chunk_size=100, overlap=20)
    assert len(chunks) > 1
    # allow some slack since we never cut mid-sentence
    assert all(len(c["text"]) <= 150 for c in chunks)


def test_chunk_text_keeps_page_metadata():
    pages = [(3, "Short text.")]
    chunks = chunk_text(pages, chunk_size=100, overlap=10)
    assert chunks[0]["page"] == 3


def test_chunk_text_handles_empty_pages():
    assert chunk_text([], chunk_size=100, overlap=10) == []
