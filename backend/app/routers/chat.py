from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..database import get_db
from ..models import Chunk, ConversationMessage, Evidence, Incident
from ..schemas import ChatRequest, ChatResponse, Citation, ConversationMessageRead, Finding
from ..services.gemini import GeminiService
from ..services.ingestion import process_evidence
from ..services.retrieval import build_citations, build_context, retrieve_chunks

router = APIRouter(prefix="/chat", tags=["chat"])
settings = get_settings()


def _recent_messages(db: Session, incident_id: int) -> list[ConversationMessage]:
    rows = list(
        db.scalars(
            select(ConversationMessage)
            .where(ConversationMessage.incident_id == incident_id)
            .order_by(ConversationMessage.created_at.desc(), ConversationMessage.id.desc())
            .limit(settings.chat_history_messages)
        ).all()
    )
    rows.reverse()
    return rows


def _history_text(messages: list[ConversationMessage]) -> str:
    return "\n".join(
        f"{'Pengguna' if item.role == 'user' else 'FactoryLens'}: {item.content}"
        for item in messages
    )


def _serialize_message(item: ConversationMessage) -> ConversationMessageRead:
    try:
        raw_citations = json.loads(item.citations_json or "[]")
        citations = [Citation(**value) for value in raw_citations if isinstance(value, dict)]
    except (json.JSONDecodeError, TypeError, ValueError):
        citations = []
    return ConversationMessageRead(
        id=item.id,
        incident_id=item.incident_id,
        role=item.role,
        content=item.content,
        citations=citations,
        confidence=item.confidence,
        created_at=item.created_at,
    )


def _candidate_evidence(db: Session, incident: Incident) -> list[Evidence]:
    """Return incident evidence plus reusable asset-level evidence."""
    return list(
        db.scalars(
            select(Evidence)
            .where(
                or_(
                    Evidence.incident_id == incident.id,
                    (Evidence.incident_id.is_(None) & (Evidence.asset_id == incident.asset_id)),
                )
            )
            .order_by(Evidence.created_at.asc(), Evidence.id.asc())
        ).all()
    )


def _needs_reindex(db: Session, evidence: Evidence) -> bool:
    if evidence.status not in {"ready", "ready_limited"}:
        return True
    return db.scalar(select(Chunk.id).where(Chunk.evidence_id == evidence.id).limit(1)) is None


def _reindex_evidence(db: Session, evidence_items: list[Evidence], *, force: bool = False) -> list[Evidence]:
    processed: list[Evidence] = []
    for evidence in evidence_items:
        if not force and not _needs_reindex(db, evidence):
            continue
        if not Path(evidence.stored_path).exists():
            evidence.status = "failed"
            evidence.error_message = "Stored evidence file is missing; upload the file again."
            db.add(evidence)
            db.commit()
            processed.append(evidence)
            continue
        processed.append(process_evidence(db, evidence))
    return processed


def _evidence_failure_detail(evidence_items: list[Evidence]) -> str:
    failures = []
    for item in evidence_items:
        if item.status in {"ready", "ready_limited"}:
            continue
        reason = (item.error_message or "processing did not create searchable chunks").strip()
        failures.append(f"{item.filename}: {reason[:240]}")
    if failures:
        return "Evidence could not be indexed. " + " | ".join(failures[:5])
    return "Evidence files exist, but no searchable text chunks were produced."


@router.get("/history/{incident_id}", response_model=list[ConversationMessageRead])
def conversation_history(incident_id: int, db: Session = Depends(get_db)) -> list[ConversationMessageRead]:
    if not db.get(Incident, incident_id):
        raise HTTPException(status_code=404, detail="Incident not found")
    messages = db.scalars(
        select(ConversationMessage)
        .where(ConversationMessage.incident_id == incident_id)
        .order_by(ConversationMessage.created_at.asc(), ConversationMessage.id.asc())
    ).all()
    return [_serialize_message(item) for item in messages]


@router.post("", response_model=ChatResponse)
def investigate(payload: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    incident = db.get(Incident, payload.incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    previous_messages = _recent_messages(db, payload.incident_id)
    history = _history_text(previous_messages)
    gemini = GeminiService()
    retrieval_question = gemini.contextualize_question(payload.question, history)
    candidates = _candidate_evidence(db, incident)

    if not candidates:
        raise HTTPException(
            status_code=409,
            detail="No evidence is attached to this incident or its asset. Upload evidence before investigating.",
        )

    def retrieve():
        return retrieve_chunks(
            db,
            incident_id=payload.incident_id,
            asset_id=incident.asset_id,
            question=retrieval_question,
            top_k=payload.top_k,
        )

    try:
        retrieved = retrieve()
    except RuntimeError:
        # Existing databases may contain vectors from another embedding model.
        # Re-index once with the currently active provider/dimension.
        _reindex_evidence(db, candidates, force=True)
        try:
            retrieved = retrieve()
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    if not retrieved:
        _reindex_evidence(db, candidates)
        try:
            retrieved = retrieve()
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    if not retrieved:
        refreshed = _candidate_evidence(db, incident)
        raise HTTPException(status_code=422, detail=_evidence_failure_detail(refreshed))

    # Save the question only after evidence retrieval succeeds. Failed requests
    # therefore do not create misleading one-sided history entries.
    db.add(ConversationMessage(incident_id=payload.incident_id, role="user", content=payload.question))
    db.commit()

    citations = build_citations(retrieved)
    context = build_context(retrieved)
    generation_error: str | None = None
    try:
        generated = gemini.answer_with_context(payload.question, context, history)
    except Exception as exc:
        # Retrieval results remain useful even if the configured Gemini model/key
        # is temporarily unavailable or invalid.
        generated = None
        generation_error = str(exc)[:300]

    if generated:
        findings = [Finding(**item) for item in generated.get("findings", []) if isinstance(item, dict)]
        response = ChatResponse(
            answer=str(generated.get("answer", "Tidak ada kesimpulan.")),
            confidence=max(0.0, min(1.0, float(generated.get("confidence", 0.5)))),
            findings=findings,
            missing_information=[str(item) for item in generated.get("missing_information", [])],
            verification_steps=[str(item) for item in generated.get("verification_steps", [])],
            citations=citations,
            mode="langchain_faiss_gemini",
        )
    else:
        top = retrieved[0]
        response = ChatResponse(
            answer=(
                f"Bukti paling relevan berasal dari {top.evidence.filename} "
                f"({citations[0].locator}). Verifikasi sumber asli sebelum menetapkan penyebab akhir."
            ),
            confidence=max(0.15, min(0.75, top.score)),
            findings=[
                Finding(
                    title="Bukti paling relevan",
                    detail=citation.excerpt,
                    support="high" if citation.score > 0.7 else "medium",
                )
                for citation in citations[:3]
            ],
            missing_information=[
                (
                    f"Sintesis Gemini tidak tersedia ({generation_error}); respons menggunakan retrieval lokal."
                    if generation_error
                    else "Gemini belum dikonfigurasi; respons menggunakan retrieval lokal tanpa sintesis AI."
                )
            ],
            verification_steps=["Buka citation dan verifikasi informasi terhadap sumber asli."],
            citations=citations,
            mode="langchain_faiss_local_retrieval",
        )

    db.add(
        ConversationMessage(
            incident_id=payload.incident_id,
            role="assistant",
            content=response.answer,
            citations_json=json.dumps([item.model_dump() for item in response.citations], ensure_ascii=False),
            confidence=response.confidence,
        )
    )
    db.commit()
    return response
