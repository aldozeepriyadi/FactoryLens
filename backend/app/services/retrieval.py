from __future__ import annotations

import json
from dataclasses import dataclass

import numpy as np
from faiss import IndexFlatL2
from langchain_community.docstore.in_memory import InMemoryDocstore
from langchain_community.vectorstores import FAISS
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..models import Chunk, Evidence
from ..schemas import Citation
from .embedding import blob_to_vector, embed_query, get_local_embedding_model


@dataclass(slots=True)
class RetrievedChunk:
    chunk: Chunk
    evidence: Evidence
    score: float
    metadata: dict


def _metadata_for(chunk: Chunk, evidence: Evidence) -> dict:
    try:
        chunk_metadata = json.loads(chunk.metadata_json or "{}")
    except json.JSONDecodeError:
        chunk_metadata = {}
    return {
        **chunk_metadata,
        "chunk_id": chunk.id,
        "evidence_id": evidence.id,
        "filename": evidence.filename,
        "modality": evidence.modality,
    }


def _build_faiss_store(
    rows: list[tuple[Chunk, Evidence]],
    *,
    dimension: int,
) -> tuple[FAISS, dict[int, tuple[Chunk, Evidence]]]:
    index = IndexFlatL2(dimension)
    vector_store = FAISS(
        # Retrieval supplies explicit vectors, so a local Embeddings object is
        # sufficient here and avoids initializing a remote client during search.
        embedding_function=get_local_embedding_model(),
        index=index,
        docstore=InMemoryDocstore(),
        index_to_docstore_id={},
        normalize_L2=True,
    )

    valid_rows: dict[int, tuple[Chunk, Evidence]] = {}
    text_embeddings: list[tuple[str, list[float]]] = []
    metadatas: list[dict] = []
    ids: list[str] = []

    for chunk, evidence in rows:
        vector = blob_to_vector(chunk.embedding)
        # Ignore vectors created by a different embedding model/dimension;
        # the chat route will trigger a one-time re-index when needed.
        if vector.size != dimension:
            continue
        valid_rows[chunk.id] = (chunk, evidence)
        text_embeddings.append((chunk.content, vector.astype(np.float32).tolist()))
        metadatas.append(_metadata_for(chunk, evidence))
        ids.append(str(chunk.id))

    if text_embeddings:
        vector_store.add_embeddings(text_embeddings, metadatas=metadatas, ids=ids)
    return vector_store, valid_rows


def retrieve_chunks(
    db: Session,
    *,
    incident_id: int,
    asset_id: int,
    question: str,
    top_k: int,
) -> list[RetrievedChunk]:
    query_vector = embed_query(question)
    rows = list(
        db.execute(
            select(Chunk, Evidence)
            .join(Evidence, Evidence.id == Chunk.evidence_id)
            .where(
                or_(
                    Chunk.incident_id == incident_id,
                    (Chunk.incident_id.is_(None) & (Chunk.asset_id == asset_id)),
                ),
                Evidence.status.in_(["ready", "ready_limited"]),
            )
        ).all()
    )
    if not rows:
        return []

    vector_store, valid_rows = _build_faiss_store(rows, dimension=int(query_vector.size))
    if not valid_rows or vector_store.index.ntotal == 0:
        raise RuntimeError(
            "Indexed evidence exists, but its embedding dimension does not match the active model. "
            "Re-index the evidence or reset the demo database."
        )

    matches = vector_store.similarity_search_with_score_by_vector(
        query_vector.astype(np.float32).tolist(),
        k=min(top_k, len(valid_rows)),
    )

    retrieved: list[RetrievedChunk] = []
    for document, distance in matches:
        chunk_id = int(document.metadata["chunk_id"])
        chunk, evidence = valid_rows[chunk_id]
        # IndexFlatL2 returns a distance where lower is better. Convert it into a
        # bounded display score; ranking remains entirely FAISS-based.
        relevance = 1.0 / (1.0 + max(0.0, float(distance)))
        retrieved.append(
            RetrievedChunk(
                chunk=chunk,
                evidence=evidence,
                score=relevance,
                metadata=document.metadata,
            )
        )
    return retrieved


def locator_for(item: RetrievedChunk) -> str:
    if "page" in item.metadata:
        return f"halaman {item.metadata['page']}"
    if "row" in item.metadata:
        return f"baris {item.metadata['row']}"
    if "start_seconds" in item.metadata:
        return f"audio {item.metadata['start_seconds']}–{item.metadata.get('end_seconds', '?')} detik"
    if item.evidence.modality == "audio":
        return "transkrip audio"
    if item.evidence.modality == "image":
        return "analisis gambar"
    return f"chunk {item.chunk.chunk_index + 1}"


def build_context(items: list[RetrievedChunk]) -> str:
    blocks = []
    for index, item in enumerate(items, start=1):
        blocks.append(
            f"[SOURCE {index}] file={item.evidence.filename}; locator={locator_for(item)}; "
            f"relevance={item.score:.3f}\n{item.chunk.content}"
        )
    return "\n\n".join(blocks)


def build_citations(items: list[RetrievedChunk]) -> list[Citation]:
    citations: list[Citation] = []
    for item in items:
        excerpt = item.chunk.content[:260] + ("…" if len(item.chunk.content) > 260 else "")
        citations.append(
            Citation(
                evidence_id=item.evidence.id,
                filename=item.evidence.filename,
                modality=item.evidence.modality,
                locator=locator_for(item),
                excerpt=excerpt,
                score=round(item.score, 4),
            )
        )
    return citations
