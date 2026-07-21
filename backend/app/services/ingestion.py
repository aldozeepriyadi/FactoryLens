from __future__ import annotations

import json
import mimetypes
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from sqlalchemy import delete
from sqlalchemy.orm import Session

from ..models import Chunk, Evidence
from .analytics import analyze_csv
from .chunking import TextSection, chunk_sections
from .embedding import embed_documents, vector_to_blob
from .gemini import GeminiService


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}
TEXT_EXTENSIONS = {".txt", ".md", ".log", ".json"}


def detect_modality(path: Path, mime_type: str | None = None) -> str:
    ext = path.suffix.lower()
    mime = mime_type or mimetypes.guess_type(path.name)[0] or ""
    if ext == ".pdf" or mime == "application/pdf":
        return "document"
    if ext == ".csv" or mime == "text/csv":
        return "tabular"
    if ext in IMAGE_EXTENSIONS or mime.startswith("image/"):
        return "image"
    if ext in AUDIO_EXTENSIONS or mime.startswith("audio/"):
        return "audio"
    if ext in TEXT_EXTENSIONS or mime.startswith("text/"):
        return "document"
    return "document"


def _extract_pdf(path: Path) -> tuple[list[TextSection], dict[str, Any]]:
    reader = PdfReader(str(path))
    sections: list[TextSection] = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            sections.append(TextSection(text=text, metadata={"page": page_number, "kind": "pdf_page"}))
    return sections, {"pages": len(reader.pages)}


def _extract_text(path: Path) -> tuple[list[TextSection], dict[str, Any]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    return [TextSection(text=text, metadata={"kind": "text_file"})], {"characters": len(text)}


def process_evidence(db: Session, evidence: Evidence) -> Evidence:
    path = Path(evidence.stored_path)
    modality = evidence.modality
    metadata: dict[str, Any] = {}
    sections: list[TextSection] = []

    try:
        if modality == "document" and path.suffix.lower() == ".pdf":
            sections, metadata = _extract_pdf(path)
        elif modality == "document":
            sections, metadata = _extract_text(path)
        elif modality == "tabular":
            summary, metadata, rows = analyze_csv(path)
            sections = [TextSection(text=summary, metadata={"kind": "csv_summary"})]
            sections.extend(TextSection(text=text, metadata=row_meta) for text, row_meta in rows)
        elif modality in {"image", "audio"}:
            extracted, metadata = GeminiService().analyze_media(path, evidence.mime_type, modality)
            sections = [TextSection(text=extracted, metadata={"kind": f"{modality}_analysis"})]
        else:
            sections, metadata = _extract_text(path)

        db.execute(delete(Chunk).where(Chunk.evidence_id == evidence.id))
        chunks = chunk_sections(sections)
        vectors = embed_documents([chunk.page_content for chunk in chunks])
        for index, (chunk, vector) in enumerate(zip(chunks, vectors, strict=True)):
            db.add(
                Chunk(
                    evidence_id=evidence.id,
                    asset_id=evidence.asset_id,
                    incident_id=evidence.incident_id,
                    chunk_index=index,
                    content=chunk.page_content,
                    embedding=vector_to_blob(vector),
                    metadata_json=json.dumps(chunk.metadata, ensure_ascii=False),
                )
            )

        evidence.extracted_text = "\n\n".join(section.text for section in sections)
        evidence.metadata_json = json.dumps(metadata, ensure_ascii=False)
        evidence.status = "ready" if chunks else "ready_limited"
        evidence.error_message = None
        db.add(evidence)
        db.commit()
        db.refresh(evidence)
        return evidence
    except Exception as exc:
        db.rollback()
        evidence.status = "failed"
        evidence.error_message = str(exc)[:1000]
        db.add(evidence)
        db.commit()
        db.refresh(evidence)
        return evidence
