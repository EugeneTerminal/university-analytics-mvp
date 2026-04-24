from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import User, UserRole
from app.schemas.analytics import AnalysisRunRead, AnalysisRunRequest, AnalyticsOptionsResponse, ChartRead
from app.services.analytics_service import AnalyticsService
from app.services.auth_service import require_roles


router = APIRouter(prefix="/analytics", tags=["analytics"])
analytics_service = AnalyticsService()


@router.get("/options", response_model=AnalyticsOptionsResponse)
def get_options(
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst, UserRole.manager))],
) -> AnalyticsOptionsResponse:
    return AnalyticsOptionsResponse(**analytics_service.get_options())


@router.post("/run", response_model=AnalysisRunRead)
def run_analysis(
    payload: AnalysisRunRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst))],
) -> AnalysisRunRead:
    return analytics_service.run_analysis(db, payload.dataset_id, payload.analysis_type, payload.parameters_json, current_user)


@router.get("/runs/{analysis_run_id}", response_model=AnalysisRunRead)
def get_analysis_run(
    analysis_run_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst, UserRole.manager))],
) -> AnalysisRunRead:
    return analytics_service.get_analysis_or_404(db, analysis_run_id)


@router.get("/runs/{analysis_run_id}/charts", response_model=list[ChartRead])
def get_charts(
    analysis_run_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst, UserRole.manager))],
) -> list[ChartRead]:
    analysis_run = analytics_service.get_analysis_or_404(db, analysis_run_id)
    return analysis_run.charts
