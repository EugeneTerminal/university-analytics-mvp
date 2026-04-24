from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.entities import AnalysisStatus, AnalysisType, ChartType


class AnalysisRunRequest(BaseModel):
    dataset_id: int
    analysis_type: AnalysisType
    parameters_json: dict[str, Any] = Field(default_factory=dict)


class AnalysisRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_id: int
    created_by: int
    analysis_type: AnalysisType
    parameters_json: dict[str, Any]
    status: AnalysisStatus
    result_json: dict[str, Any] | None
    created_at: datetime


class ChartRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    analysis_run_id: int
    chart_type: ChartType
    title: str
    data_json: list[dict[str, Any]] | dict[str, Any]
    config_json: dict[str, Any]


class AnalyticsOptionsResponse(BaseModel):
    analysis_types: list[AnalysisType]
    filters: dict[str, Any]
    notes: list[str]
