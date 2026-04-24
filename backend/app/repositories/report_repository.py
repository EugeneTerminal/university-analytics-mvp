from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import Report


def list_reports(db: Session) -> list[Report]:
    return list(db.scalars(select(Report).order_by(Report.created_at.desc())).all())


def get_report(db: Session, report_id: int) -> Report | None:
    return db.scalar(select(Report).where(Report.id == report_id))
