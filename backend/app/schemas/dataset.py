from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict

from app.models.entities import DatasetStatus


class DatasetTableRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    schema_json: dict[str, Any]
    preview_json: list[dict[str, Any]]


class DatasetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    source_id: int
    uploaded_by: int
    status: DatasetStatus
    period_start: str | None
    period_end: str | None
    original_filename: str
    row_count: int
    validation_summary: dict[str, Any]
    created_at: datetime
    tables: list[DatasetTableRead] = []


class DatasetPreviewResponse(BaseModel):
    dataset_id: int
    preview: list[dict[str, Any]]
    schema: dict[str, Any]
    row_count: int


class DatasetValidationResponse(BaseModel):
    dataset_id: int
    validation_summary: dict[str, Any]


class DatasetActionResponse(BaseModel):
    dataset_id: int
    status: DatasetStatus
    message: str
