from pypdf import PdfReader


def load_pdf_text(pdf_path: str):
    """Extract text from a PDF, page by page.

    Returns a list of (page_number, text) tuples, skipping blank pages.
    Keeping the page number lets us cite which page a chunk came from later.
    """
    reader = PdfReader(pdf_path)
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append((i, text))
    return pages
