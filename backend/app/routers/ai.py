from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import User, UserRole
from app.schemas.ai import AiExplanationRead
from app.services.ai_service import AiService
from app.services.auth_service import require_roles


router = APIRouter(prefix="/ai", tags=["ai"])
ai_service = AiService()


@router.post("/explain-analysis/{analysis_run_id}", response_model=AiExplanationRead)
def explain_analysis(
    analysis_run_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst))],
) -> AiExplanationRead:
    return ai_service.explain_analysis(db, analysis_run_id, current_user)


@router.post("/explain-chart/{chart_id}", response_model=AiExplanationRead)
def explain_chart(
    chart_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst))],
) -> AiExplanationRead:
    return ai_service.explain_chart(db, chart_id, current_user)


@router.get("/explanations/{explanation_id}", response_model=AiExplanationRead)
def get_explanation(
    explanation_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_roles(UserRole.admin, UserRole.analyst, UserRole.manager))],
) -> AiExplanationRead:
    return ai_service.get_explanation(db, explanation_id)
