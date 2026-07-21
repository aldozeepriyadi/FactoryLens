from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..models import Incident
from ..schemas import IncidentCreate, IncidentRead

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.get("", response_model=list[IncidentRead])
def list_incidents(db: Session = Depends(get_db)) -> list[Incident]:
    statement = select(Incident).options(selectinload(Incident.asset)).order_by(Incident.occurred_at.desc())
    return list(db.scalars(statement).all())


@router.post("", response_model=IncidentRead, status_code=201)
def create_incident(payload: IncidentCreate, db: Session = Depends(get_db)) -> Incident:
    if db.scalar(select(Incident).where(Incident.incident_code == payload.incident_code)):
        raise HTTPException(status_code=409, detail="Incident code already exists")
    incident = Incident(**payload.model_dump())
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return incident


@router.get("/{incident_id}", response_model=IncidentRead)
def get_incident(incident_id: int, db: Session = Depends(get_db)) -> Incident:
    incident = db.scalar(
        select(Incident).options(selectinload(Incident.asset)).where(Incident.id == incident_id)
    )
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident

@router.get("/{incident_id}/sensor-series")
def get_sensor_series(incident_id: int, db: Session = Depends(get_db)) -> list[dict]:
    """Return a compact sensor series from the first CSV evidence attached to an incident."""
    from pathlib import Path

    import pandas as pd

    from ..models import Evidence

    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    evidence = db.scalar(
        select(Evidence)
        .where(Evidence.incident_id == incident_id, Evidence.modality == "tabular", Evidence.status == "ready")
        .order_by(Evidence.created_at.desc())
    )
    if not evidence:
        return []

    frame = pd.read_csv(Path(evidence.stored_path)).head(1000)
    timestamp = next((c for c in frame.columns if c.lower() in {"timestamp", "time", "datetime"}), None)
    temperature = next((c for c in frame.columns if "temp" in c.lower()), None)
    vibration = next((c for c in frame.columns if "vib" in c.lower()), None)
    current = next((c for c in frame.columns if "current" in c.lower()), None)
    rpm = next((c for c in frame.columns if c.lower() == "rpm"), None)

    if not timestamp:
        return []
    rows: list[dict] = []
    for _, row in frame.iterrows():
        item = {"timestamp": str(row[timestamp])}
        if temperature:
            item["temperature"] = None if pd.isna(row[temperature]) else float(row[temperature])
        if vibration:
            item["vibration"] = None if pd.isna(row[vibration]) else float(row[vibration])
        if current:
            item["current"] = None if pd.isna(row[current]) else float(row[current])
        if rpm:
            item["rpm"] = None if pd.isna(row[rpm]) else float(row[rpm])
        rows.append(item)
    return rows
