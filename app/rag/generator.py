import requests

from app.config import settings

NOT_FOUND_PHRASE = "The document does not contain information to answer this question."


def build_prompt(query: str, chunks: list) -> str:
    context = "\n\n".join(
        f"[Chunk {c['id']} | Page {c['page']}]\n{c['text']}" for c in chunks
    )
    return f"""You are a precise assistant answering questions about the AWS Customer Agreement.
Use ONLY the context below. Do not use outside knowledge. If the answer is not
present in the context, respond with exactly this sentence and nothing else:
"{NOT_FOUND_PHRASE}"

Context:
{context}

Question: {query}

Answer:"""


def _call_ollama(prompt: str) -> str:
    response = requests.post(
        f"{settings.OLLAMA_BASE_URL}/api/generate",
        json={"model": settings.OLLAMA_MODEL, "prompt": prompt, "stream": False},
        timeout=60,
    )
    response.raise_for_status()
    return response.json().get("response", "").strip()


def _call_openai(prompt: str) -> str:
    headers = {"Authorization": f"Bearer {settings.OPENAI_API_KEY}"}
    payload = {
        "model": settings.OPENAI_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
    }
    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers=headers,
        json=payload,
        timeout=60,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()


def generate_answer(query: str, chunks: list, similarity_threshold: float = None):
    """Calls the LLM with retrieved context, or short-circuits to the
    'not found' response if retrieval confidence is too low to bother
    calling the LLM at all (saves a call and avoids hallucination risk).

    Returns (answer_text, found_in_context: bool).
    """
    threshold = (
        similarity_threshold if similarity_threshold is not None else settings.SIMILARITY_THRESHOLD
    )

    if not chunks or chunks[0]["score"] < threshold:
        return NOT_FOUND_PHRASE, False

    prompt = build_prompt(query, chunks)

    if settings.LLM_PROVIDER == "openai":
        answer = _call_openai(prompt)
    else:
        answer = _call_ollama(prompt)

    found = NOT_FOUND_PHRASE.lower() not in answer.lower()
    return answer, found
