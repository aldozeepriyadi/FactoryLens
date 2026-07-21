from __future__ import annotations

import mimetypes
import sys
import shutil
from datetime import date, datetime, timedelta
from pathlib import Path

from sqlalchemy import select

from .config import get_settings
from .database import Base, SessionLocal, engine
from .models import Asset, Evidence, Incident
from .services.ingestion import detect_modality, process_evidence


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def seed(*, reset: bool = False) -> None:
    if reset:
        Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    settings = get_settings()
    db = SessionLocal()
    try:
        if db.scalar(select(Asset).limit(1)):
            print("Database already contains assets; seed skipped.")
            return

        assets = [
            Asset(
                code="CV-MTR-002",
                name="Conveyor Motor 02",
                location="Assembly Line A",
                asset_type="Induction Motor",
                status="investigation",
                last_service_date=date.today() - timedelta(days=92),
            ),
            Asset(
                code="PKG-UNIT-01",
                name="Packaging Unit 01",
                location="Packaging Hall",
                asset_type="Packaging Machine",
                status="operational",
                last_service_date=date.today() - timedelta(days=21),
            ),
            Asset(
                code="CMP-AIR-03",
                name="Air Compressor 03",
                location="Utility Room",
                asset_type="Rotary Screw Compressor",
                status="operational",
                last_service_date=date.today() - timedelta(days=45),
            ),
        ]
        db.add_all(assets)
        db.flush()

        incident = Incident(
            incident_code="INC-2026-0042",
            asset_id=assets[0].id,
            title="High temperature and abnormal vibration",
            severity="critical",
            status="investigating",
            occurred_at=datetime.now() - timedelta(hours=6),
            description="Motor stopped after temperature and vibration increased during production shift B.",
        )
        db.add(incident)
        db.commit()
        db.refresh(incident)

        demo_dir = project_root() / "sample_data" / "demo"
        reference_dir = project_root() / "sample_data" / "reference_docs"
        candidates = list(demo_dir.glob("*")) + list(reference_dir.glob("*.pdf"))
        for source in candidates:
            if not source.is_file() or source.name.lower().startswith("readme"):
                continue
            target = settings.upload_dir / f"seed_{source.name}"
            shutil.copy2(source, target)
            mime = mimetypes.guess_type(source.name)[0] or "application/octet-stream"
            evidence = Evidence(
                asset_id=assets[0].id,
                incident_id=incident.id,
                filename=source.name,
                stored_path=str(target),
                mime_type=mime,
                modality=detect_modality(target, mime),
                status="processing",
                file_size=target.stat().st_size,
            )
            db.add(evidence)
            db.commit()
            db.refresh(evidence)
            process_evidence(db, evidence)
            print(f"Ingested {source.name}")
    finally:
        db.close()


if __name__ == "__main__":
    seed(reset="--reset" in sys.argv)
