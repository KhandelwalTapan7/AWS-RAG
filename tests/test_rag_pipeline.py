from app.rag.generator import NOT_FOUND_PHRASE, generate_answer


def test_generate_answer_returns_not_found_when_no_chunks():
    answer, found = generate_answer("irrelevant question", [], similarity_threshold=0.35)
    assert found is False
    assert answer == NOT_FOUND_PHRASE


def test_generate_answer_returns_not_found_below_threshold():
    chunks = [{"id": 0, "text": "some text", "page": 1, "score": 0.1}]
    answer, found = generate_answer("irrelevant", chunks, similarity_threshold=0.35)
    assert found is False
    assert answer == NOT_FOUND_PHRASE
