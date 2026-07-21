from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Asset, Evidence, Incident
from ..schemas import DashboardStats

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
def dashboard_stats(db: Session = Depends(get_db)) -> DashboardStats:
    return DashboardStats(
        assets=db.scalar(select(func.count(Asset.id))) or 0,
        open_incidents=db.scalar(select(func.count(Incident.id)).where(Incident.status != "resolved")) or 0,
        critical_incidents=db.scalar(
            select(func.count(Incident.id)).where(Incident.severity == "critical", Incident.status != "resolved")
        ) or 0,
        evidence_items=db.scalar(select(func.count(Evidence.id))) or 0,
        processed_evidence=db.scalar(select(func.count(Evidence.id)).where(Evidence.status == "ready")) or 0,
    )
