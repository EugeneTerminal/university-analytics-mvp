from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.entities import Report, ReportStatus, User
from app.repositories.analysis_repository import get_analysis_run
from app.repositories.report_repository import get_report
from app.services.audit_service import log_action


class ReportService:
    def create_from_analysis(self, db: Session, analysis_run_id: int, user: User) -> Report:
        analysis_run = get_analysis_run(db, analysis_run_id)
        if not analysis_run:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis run not found")

        latest_explanation = analysis_run.explanations[-1].explanation_text if analysis_run.explanations else ""
        current_version = max((report.version for report in analysis_run.reports), default=0)
        report = Report(
            title=f"Management report for dataset {analysis_run.dataset_id}",
            dataset_id=analysis_run.dataset_id,
            analysis_run_id=analysis_run.id,
            created_by=user.id,
            status=ReportStatus.draft,
            version=current_version + 1,
            content_json={
                "summary": latest_explanation or "Add management summary here.",
                "analysis_result": analysis_run.result_json,
                "recommendations": [
                    "Review the highlighted indicators.",
                    "Validate conclusions with domain experts.",
                ],
            },
        )
        db.add(report)
        log_action(db, user, "report.create_from_analysis", "Report", analysis_run.id)
        db.commit()
        db.refresh(report)
        return report

    def update_report(self, db: Session, report_id: int, payload: dict, user: User) -> Report:
        report = self.get_report_or_404(db, report_id)
        if payload.get("title"):
            report.title = payload["title"]
        if payload.get("status"):
            report.status = payload["status"]
        if payload.get("content_json"):
            report.content_json = payload["content_json"]
        log_action(db, user, "report.update", "Report", report.id)
        db.commit()
        db.refresh(report)
        return report

    def approve_report(self, db: Session, report_id: int, user: User) -> Report:
        report = self.get_report_or_404(db, report_id)
        report.status = ReportStatus.approved
        log_action(db, user, "report.approve", "Report", report.id)
        db.commit()
        db.refresh(report)
        return report

    def new_version(self, db: Session, report_id: int, user: User) -> Report:
        report = self.get_report_or_404(db, report_id)
        duplicated = Report(
            title=report.title,
            dataset_id=report.dataset_id,
            analysis_run_id=report.analysis_run_id,
            created_by=user.id,
            status=ReportStatus.draft,
            version=report.version + 1,
            content_json=report.content_json,
        )
        db.add(duplicated)
        log_action(db, user, "report.new_version", "Report", report.id, {"new_version": duplicated.version})
        db.commit()
        db.refresh(duplicated)
        return duplicated

    def get_report_or_404(self, db: Session, report_id: int) -> Report:
        report = get_report(db, report_id)
        if not report:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")
        return report
