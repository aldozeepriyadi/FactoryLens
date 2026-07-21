from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AssetCreate(BaseModel):
    code: str
    name: str
    location: str = ""
    asset_type: str = "Machine"
    status: str = "operational"
    last_service_date: date | None = None


class AssetRead(AssetCreate):
    id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class IncidentCreate(BaseModel):
    incident_code: str
    asset_id: int
    title: str
    severity: str = "medium"
    status: str = "investigating"
    occurred_at: datetime
    description: str = ""


class IncidentRead(IncidentCreate):
    id: int
    created_at: datetime
    asset: AssetRead | None = None
    model_config = ConfigDict(from_attributes=True)


class EvidenceRead(BaseModel):
    id: int
    asset_id: int
    incident_id: int | None
    filename: str
    mime_type: str
    modality: str
    status: str
    file_size: int
    metadata: dict[str, Any] = Field(default_factory=dict)
    error_message: str | None = None
    created_at: datetime


class Citation(BaseModel):
    evidence_id: int
    filename: str
    modality: str
    locator: str
    excerpt: str
    score: float


class ChatRequest(BaseModel):
    incident_id: int
    question: str = Field(min_length=3, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=10)


class ConversationMessageRead(BaseModel):
    id: int
    incident_id: int
    role: str
    content: str
    citations: list[Citation] = Field(default_factory=list)
    confidence: float | None = None
    created_at: datetime


class Finding(BaseModel):
    title: str
    detail: str
    support: str = "medium"


class ChatResponse(BaseModel):
    answer: str
    confidence: float
    findings: list[Finding] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    verification_steps: list[str] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)
    mode: str


class DashboardStats(BaseModel):
    assets: int
    open_incidents: int
    critical_incidents: int
    evidence_items: int
    processed_evidence: int
