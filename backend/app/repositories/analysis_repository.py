from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.entities import AnalysisRun, Chart


def get_analysis_run(db: Session, analysis_run_id: int) -> AnalysisRun | None:
    stmt = (
        select(AnalysisRun)
        .options(selectinload(AnalysisRun.charts), selectinload(AnalysisRun.explanations))
        .where(AnalysisRun.id == analysis_run_id)
    )
    return db.scalar(stmt)


def get_chart(db: Session, chart_id: int) -> Chart | None:
    return db.scalar(select(Chart).where(Chart.id == chart_id))
