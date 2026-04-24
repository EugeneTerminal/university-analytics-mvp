from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import User, UserRole
from app.repositories.report_repository import list_reports
from app.schemas.report import ReportRead, ReportUpdateRequest
from app.services.auth_service import require_roles
from app.services.report_service import ReportService


router = APIRouter(prefix="/reports", tags=["reports"])
report_service = ReportService()


@router.post("/from-analysis/{analysis_run_id}", response_model=ReportRead)
def create_report(
    analysis_run_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst))],
) -> ReportRead:
    return report_service.create_from_analysis(db, analysis_run_id, current_user)


@router.get("", response_model=list[ReportRead])
def get_reports(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst, UserRole.manager))],
) -> list[ReportRead]:
    return list_reports(db)


@router.get("/{report_id}", response_model=ReportRead)
def get_report(
    report_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst, UserRole.manager))],
) -> ReportRead:
    return report_service.get_report_or_404(db, report_id)


@router.put("/{report_id}", response_model=ReportRead)
def update_report(
    report_id: int,
    payload: ReportUpdateRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst))],
) -> ReportRead:
    return report_service.update_report(db, report_id, payload.model_dump(exclude_none=True), current_user)


@router.post("/{report_id}/approve", response_model=ReportRead)
def approve_report(
    report_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin))],
) -> ReportRead:
    return report_service.approve_report(db, report_id, current_user)


@router.post("/{report_id}/new-version", response_model=ReportRead)
def new_version(
    report_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst))],
) -> ReportRead:
    return report_service.new_version(db, report_id, current_user)
