from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from sqlalchemy import DateTime, Enum as SqlEnum, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from app.database import Base


def json_type() -> type[JSON] | type[JSONB]:
    return JSON


class UserRole(str, Enum):
    admin = "admin"
    analyst = "analyst"
    manager = "manager"


class DataSourceType(str, Enum):
    file = "file"
    onec_api = "onec_api"
    odata = "odata"


class DatasetStatus(str, Enum):
    uploaded = "uploaded"
    validation_failed = "validation_failed"
    verified = "verified"
    rejected = "rejected"
    ready_for_analysis = "ready_for_analysis"
    analyzed = "analyzed"
    archived = "archived"


class AnalysisType(str, Enum):
    aggregation = "aggregation"
    dynamics = "dynamics"
    comparison = "comparison"
    deviations = "deviations"
    kpi = "kpi"
    mixed = "mixed"


class AnalysisStatus(str, Enum):
    draft = "draft"
    completed = "completed"
    failed = "failed"


class ChartType(str, Enum):
    line = "line"
    bar = "bar"
    pie = "pie"
    table = "table"
    kpi = "kpi"


class ReportStatus(str, Enum):
    draft = "draft"
    reviewed = "reviewed"
    approved = "approved"
    archived = "archived"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(SqlEnum(UserRole), nullable=False, default=UserRole.analyst)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    uploaded_datasets: Mapped[list["Dataset"]] = relationship(back_populates="uploader")
    analysis_runs: Mapped[list["AnalysisRun"]] = relationship(back_populates="creator")
    reports: Mapped[list["Report"]] = relationship(back_populates="creator")
    audit_logs: Mapped[list["AuditLog"]] = relationship(back_populates="user")


class DataSource(Base):
    __tablename__ = "data_sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    source_type: Mapped[DataSourceType] = mapped_column(SqlEnum(DataSourceType), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    datasets: Mapped[list["Dataset"]] = relationship(back_populates="source")


class Dataset(Base):
    __tablename__ = "datasets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    source_id: Mapped[int] = mapped_column(ForeignKey("data_sources.id"), nullable=False)
    uploaded_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    status: Mapped[DatasetStatus] = mapped_column(SqlEnum(DatasetStatus), nullable=False, default=DatasetStatus.uploaded)
    period_start: Mapped[str | None] = mapped_column(String(50))
    period_end: Mapped[str | None] = mapped_column(String(50))
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    row_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    validation_summary: Mapped[dict[str, Any]] = mapped_column(json_type(), nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    source: Mapped["DataSource"] = relationship(back_populates="datasets")
    uploader: Mapped["User"] = relationship(back_populates="uploaded_datasets")
    tables: Mapped[list["DatasetTable"]] = relationship(back_populates="dataset", cascade="all, delete-orphan")
    analysis_runs: Mapped[list["AnalysisRun"]] = relationship(back_populates="dataset")
    reports: Mapped[list["Report"]] = relationship(back_populates="dataset")


class DatasetTable(Base):
    __tablename__ = "dataset_tables"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    dataset_id: Mapped[int] = mapped_column(ForeignKey("datasets.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    schema_json: Mapped[dict[str, Any]] = mapped_column(json_type(), nullable=False, default=dict)
    preview_json: Mapped[list[dict[str, Any]]] = mapped_column(json_type(), nullable=False, default=list)
    raw_data_path: Mapped[str | None] = mapped_column(String(500))
    raw_json: Mapped[list[dict[str, Any]] | None] = mapped_column(json_type())

    dataset: Mapped["Dataset"] = relationship(back_populates="tables")


class AnalysisRun(Base):
    __tablename__ = "analysis_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    dataset_id: Mapped[int] = mapped_column(ForeignKey("datasets.id"), nullable=False)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    analysis_type: Mapped[AnalysisType] = mapped_column(SqlEnum(AnalysisType), nullable=False)
    parameters_json: Mapped[dict[str, Any]] = mapped_column(json_type(), nullable=False, default=dict)
    status: Mapped[AnalysisStatus] = mapped_column(SqlEnum(AnalysisStatus), nullable=False, default=AnalysisStatus.draft)
    result_json: Mapped[dict[str, Any] | None] = mapped_column(json_type())
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    dataset: Mapped["Dataset"] = relationship(back_populates="analysis_runs")
    creator: Mapped["User"] = relationship(back_populates="analysis_runs")
    charts: Mapped[list["Chart"]] = relationship(back_populates="analysis_run", cascade="all, delete-orphan")
    explanations: Mapped[list["AiExplanation"]] = relationship(back_populates="analysis_run")
    reports: Mapped[list["Report"]] = relationship(back_populates="analysis_run")


class Chart(Base):
    __tablename__ = "charts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    analysis_run_id: Mapped[int] = mapped_column(ForeignKey("analysis_runs.id"), nullable=False)
    chart_type: Mapped[ChartType] = mapped_column(SqlEnum(ChartType), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    data_json: Mapped[list[dict[str, Any]] | dict[str, Any]] = mapped_column(json_type(), nullable=False)
    config_json: Mapped[dict[str, Any]] = mapped_column(json_type(), nullable=False, default=dict)

    analysis_run: Mapped["AnalysisRun"] = relationship(back_populates="charts")
    explanations: Mapped[list["AiExplanation"]] = relationship(back_populates="chart")


class AiExplanation(Base):
    __tablename__ = "ai_explanations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    analysis_run_id: Mapped[int] = mapped_column(ForeignKey("analysis_runs.id"), nullable=False)
    chart_id: Mapped[int | None] = mapped_column(ForeignKey("charts.id"))
    prompt_json: Mapped[dict[str, Any]] = mapped_column(json_type(), nullable=False, default=dict)
    explanation_text: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="completed")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    analysis_run: Mapped["AnalysisRun"] = relationship(back_populates="explanations")
    chart: Mapped["Chart"] = relationship(back_populates="explanations")


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    dataset_id: Mapped[int] = mapped_column(ForeignKey("datasets.id"), nullable=False)
    analysis_run_id: Mapped[int] = mapped_column(ForeignKey("analysis_runs.id"), nullable=False)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    status: Mapped[ReportStatus] = mapped_column(SqlEnum(ReportStatus), nullable=False, default=ReportStatus.draft)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    content_json: Mapped[dict[str, Any]] = mapped_column(json_type(), nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    dataset: Mapped["Dataset"] = relationship(back_populates="reports")
    analysis_run: Mapped["AnalysisRun"] = relationship(back_populates="reports")
    creator: Mapped["User"] = relationship(back_populates="reports")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    action: Mapped[str] = mapped_column(String(255), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(100), nullable=False)
    payload_json: Mapped[dict[str, Any]] = mapped_column(json_type(), nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="audit_logs")
