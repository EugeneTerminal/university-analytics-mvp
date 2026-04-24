from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.analytics.engine import AnalyticsEngine
from app.importers.file_importer import FileImporter
from app.models.entities import AnalysisRun, AnalysisStatus, AnalysisType, Chart, DatasetStatus, User
from app.repositories.analysis_repository import get_analysis_run
from app.repositories.dataset_repository import get_dataset
from app.services.audit_service import log_action


class AnalyticsService:
    def __init__(self) -> None:
        self.engine = AnalyticsEngine()
        self.importer = FileImporter()

    def get_options(self) -> dict:
        return {
            "analysis_types": ["aggregation", "dynamics", "comparison", "deviations", "kpi", "mixed"],
            "filters": {
                "period_range": True,
                "department": True,
                "activity_type": True,
                "indicator_name": True,
                "deviation_threshold": True,
            },
            "notes": [
                "MVP analytics work best with demo columns period, department, activity_type, indicator_name and indicator_value.",
                "Results are generated from aggregated values and remain extensible for future Power BI and 1C integrations.",
            ],
        }

    def run_analysis(self, db: Session, dataset_id: int, analysis_type: AnalysisType, parameters_json: dict, user: User) -> AnalysisRun:
        dataset = get_dataset(db, dataset_id)
        if not dataset:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dataset not found")
        if dataset.status not in {DatasetStatus.verified, DatasetStatus.ready_for_analysis, DatasetStatus.analyzed}:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Dataset must be verified before running analytics.",
            )
        if not dataset.tables:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Dataset has no attached tables.")

        dataframe = self.importer.read_dataframe(dataset.tables[0].raw_data_path)
        try:
            result_json, charts_payload = self.engine.run(dataframe, analysis_type, parameters_json)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

        analysis_run = AnalysisRun(
            dataset_id=dataset.id,
            created_by=user.id,
            analysis_type=analysis_type,
            parameters_json=parameters_json,
            status=AnalysisStatus.completed,
            result_json=result_json,
        )
        db.add(analysis_run)
        db.flush()

        for chart_payload in charts_payload:
            chart = Chart(
                analysis_run_id=analysis_run.id,
                chart_type=chart_payload["chart_type"],
                title=chart_payload["title"],
                data_json=chart_payload["data_json"],
                config_json=chart_payload["config_json"],
            )
            db.add(chart)

        dataset.status = DatasetStatus.analyzed
        log_action(db, user, "analytics.run", "AnalysisRun", analysis_run.id, {"analysis_type": analysis_type.value})
        db.commit()
        return self.get_analysis_or_404(db, analysis_run.id)

    def get_analysis_or_404(self, db: Session, analysis_run_id: int) -> AnalysisRun:
        analysis_run = get_analysis_run(db, analysis_run_id)
        if not analysis_run:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis run not found")
        return analysis_run
