import re


def _split_into_sentences(text: str):
    return re.split(r"(?<=[.!?])\s+", text)


def chunk_text(pages, chunk_size: int = 800, overlap: int = 100):
    """Chunk page text into overlapping windows.

    Design choice: chunk on sentence boundaries rather than a hard
    character cut, so we never split a clause (e.g. "...30 days'
    notice." gets cut from "...we may terminate...") across two chunks.
    Each chunk carries the source page number for citation in /ask responses.

    chunk_size / overlap are character counts, not tokens — simple, and
    accurate enough for a legal-prose document like this one. See README
    for the reasoning behind the specific values chosen.
    """
    chunks = []
    chunk_id = 0

    for page_num, text in pages:
        sentences = _split_into_sentences(text)
        current = ""

        for sentence in sentences:
            if len(current) + len(sentence) + 1 <= chunk_size:
                current = f"{current} {sentence}".strip()
            else:
                if current:
                    chunks.append({"id": chunk_id, "text": current, "page": page_num})
                    chunk_id += 1
                # carry the tail of the previous chunk forward as overlap
                overlap_text = current[-overlap:] if overlap > 0 else ""
                current = f"{overlap_text} {sentence}".strip()

        if current:
            chunks.append({"id": chunk_id, "text": current, "page": page_num})
            chunk_id += 1

    return chunks
