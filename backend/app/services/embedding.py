from __future__ import annotations

import hashlib
import re
from functools import lru_cache

import numpy as np
from langchain_core.embeddings import Embeddings
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from ..config import get_settings


_TOKEN_PATTERN = re.compile(r"[\w.-]+", re.UNICODE)


class LocalHashEmbeddings(Embeddings):
    """Deterministic offline embeddings used when a Gemini key is unavailable.

    This is intentionally lightweight. It keeps evidence ingestion and FAISS
    retrieval functional for local development, while Gemini remains the
    preferred embedding provider when configured.
    """

    def __init__(self, dimension: int = 512) -> None:
        if dimension < 64:
            raise ValueError("Local embedding dimension must be at least 64")
        self.dimension = dimension

    def _embed(self, text: str) -> list[float]:
        vector = np.zeros(self.dimension, dtype=np.float32)
        normalized = text.casefold().strip()
        tokens = _TOKEN_PATTERN.findall(normalized)

        # Mix word tokens and short character n-grams so Indonesian technical
        # terms, filenames, codes, and minor spelling variants remain searchable.
        features: list[str] = tokens[:4000]
        compact = " ".join(tokens)
        for n in (3, 4, 5):
            features.extend(compact[index : index + n] for index in range(max(0, len(compact) - n + 1)))

        if not features:
            return vector.tolist()

        for feature in features[:12000]:
            digest = hashlib.blake2b(feature.encode("utf-8"), digest_size=16).digest()
            index = int.from_bytes(digest[:8], "little") % self.dimension
            sign = 1.0 if digest[8] & 1 else -1.0
            vector[index] += sign

        norm = float(np.linalg.norm(vector))
        if norm > 0:
            vector /= norm
        return vector.tolist()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)


@lru_cache(maxsize=1)
def get_local_embedding_model() -> LocalHashEmbeddings:
    settings = get_settings()
    return LocalHashEmbeddings(settings.local_embedding_dimension)


@lru_cache(maxsize=1)
def get_embedding_model() -> Embeddings:
    settings = get_settings()
    if settings.gemini_api_key:
        return GoogleGenerativeAIEmbeddings(
            model=settings.gemini_embedding_model,
            api_key=settings.gemini_api_key,
            output_dimensionality=settings.gemini_embedding_dimension,
        )

    if settings.allow_local_embedding_fallback:
        return get_local_embedding_model()

    raise RuntimeError(
        "GEMINI_API_KEY is required for LangChain Gemini embeddings. "
        "Add it to backend/.env, or enable ALLOW_LOCAL_EMBEDDING_FALLBACK=true."
    )


def embedding_mode() -> str:
    settings = get_settings()
    if settings.gemini_api_key:
        return "gemini_with_local_fallback" if settings.allow_local_embedding_fallback else "gemini"
    return "local_hash" if settings.allow_local_embedding_fallback else "unavailable"


def embed_documents(texts: list[str]) -> list[np.ndarray]:
    if not texts:
        return []
    settings = get_settings()
    try:
        vectors = get_embedding_model().embed_documents(texts)
    except Exception:
        if not settings.allow_local_embedding_fallback:
            raise
        vectors = get_local_embedding_model().embed_documents(texts)
    return [np.asarray(vector, dtype=np.float32) for vector in vectors]


def embed_query(text: str) -> np.ndarray:
    settings = get_settings()
    try:
        vector = get_embedding_model().embed_query(text)
    except Exception:
        if not settings.allow_local_embedding_fallback:
            raise
        vector = get_local_embedding_model().embed_query(text)
    return np.asarray(vector, dtype=np.float32)


def vector_to_blob(vector: np.ndarray) -> bytes:
    return np.asarray(vector, dtype=np.float32).tobytes()


def blob_to_vector(blob: bytes) -> np.ndarray:
    return np.frombuffer(blob, dtype=np.float32)
