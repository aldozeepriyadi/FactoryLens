from __future__ import annotations

import json
import mimetypes
import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..database import get_db
from ..models import Asset, Evidence, Incident
from ..schemas import EvidenceRead
from ..services.ingestion import detect_modality, process_evidence

router = APIRouter(prefix="/evidence", tags=["evidence"])
settings = get_settings()


def serialize_evidence(item: Evidence) -> EvidenceRead:
    try:
        metadata = json.loads(item.metadata_json or "{}")
    except json.JSONDecodeError:
        metadata = {}
    return EvidenceRead(
        id=item.id,
        asset_id=item.asset_id,
        incident_id=item.incident_id,
        filename=item.filename,
        mime_type=item.mime_type,
        modality=item.modality,
        status=item.status,
        file_size=item.file_size,
        metadata=metadata,
        error_message=item.error_message,
        created_at=item.created_at,
    )


@router.get("", response_model=list[EvidenceRead])
def list_evidence(
    incident_id: int | None = None,
    asset_id: int | None = None,
    db: Session = Depends(get_db),
) -> list[EvidenceRead]:
    statement = select(Evidence).order_by(Evidence.created_at.desc())
    if incident_id is not None:
        statement = statement.where(Evidence.incident_id == incident_id)
    if asset_id is not None:
        statement = statement.where(Evidence.asset_id == asset_id)
    return [serialize_evidence(item) for item in db.scalars(statement).all()]


@router.post("/upload", response_model=EvidenceRead, status_code=201)
def upload_evidence(
    asset_id: int = Form(...),
    incident_id: int | None = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> EvidenceRead:
    if not db.get(Asset, asset_id):
        raise HTTPException(status_code=404, detail="Asset not found")
    if incident_id is not None:
        incident = db.get(Incident, incident_id)
        if not incident or incident.asset_id != asset_id:
            raise HTTPException(status_code=400, detail="Incident does not belong to asset")

    safe_name = Path(file.filename or "upload.bin").name
    suffix = Path(safe_name).suffix
    stored_path = settings.upload_dir / f"{uuid4().hex}{suffix}"
    size_limit = settings.max_upload_mb * 1024 * 1024

    with stored_path.open("wb") as target:
        shutil.copyfileobj(file.file, target)
    file_size = stored_path.stat().st_size
    if file_size > size_limit:
        stored_path.unlink(missing_ok=True)
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.max_upload_mb} MB limit")

    mime_type = file.content_type or mimetypes.guess_type(safe_name)[0] or "application/octet-stream"
    evidence = Evidence(
        asset_id=asset_id,
        incident_id=incident_id,
        filename=safe_name,
        stored_path=str(stored_path),
        mime_type=mime_type,
        modality=detect_modality(stored_path, mime_type),
        status="processing",
        file_size=file_size,
    )
    db.add(evidence)
    db.commit()
    db.refresh(evidence)
    processed = process_evidence(db, evidence)
    return serialize_evidence(processed)


@router.get("/{evidence_id}/download")
def download_evidence(evidence_id: int, db: Session = Depends(get_db)) -> FileResponse:
    evidence = db.get(Evidence, evidence_id)
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    path = Path(evidence.stored_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Stored file not found")
    return FileResponse(path, media_type=evidence.mime_type, filename=evidence.filename)
