from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.entities import ReportStatus


class ReportUpdateRequest(BaseModel):
    title: str | None = None
    status: ReportStatus | None = None
    content_json: dict[str, Any] = Field(default_factory=dict)


class ReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    dataset_id: int
    analysis_run_id: int
    created_by: int
    status: ReportStatus
    version: int
    content_json: dict[str, Any]
    created_at: datetime
