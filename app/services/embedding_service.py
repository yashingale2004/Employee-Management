from openai import OpenAI

from app.core.config import (
    GENAI_API_KEY,
    GENAI_BASE_URL,
    GENAI_EMBEDDING_MODEL,
)


embedding_client = OpenAI(
    api_key=GENAI_API_KEY,
    base_url=GENAI_BASE_URL,
)


def create_embedding(
    text: str,
) -> list :
    """
    Convert one text value into an embedding vector.
    """

    cleaned_text = text.strip()

    if not cleaned_text:
        raise ValueError(
            "Cannot create an embedding for empty text."
        )

    response = embedding_client.embeddings.create(
        model=GENAI_EMBEDDING_MODEL,
        input=cleaned_text,
    )

    if not response.data:
        raise RuntimeError(
            "The embedding service returned no data."
        )

    return response.data[0].embedding


def create_embeddings(
    texts: list[str],
) -> list[list[float]]:
    """
    Convert multiple text values into embedding vectors
    in one API request.
    """

    cleaned_texts = [
        text.strip()
        for text in texts
        if text and text.strip()
    ]

    if not cleaned_texts:
        return []

    response = embedding_client.embeddings.create(
        model=GENAI_EMBEDDING_MODEL,
        input=cleaned_texts,
    )

    sorted_data = sorted(
        response.data,
        key=lambda item: item.index,
    )

    return [
        item.embedding
        for item in sorted_data
    ]