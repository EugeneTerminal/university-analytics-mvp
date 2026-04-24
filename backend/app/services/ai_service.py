from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ai.explanation_service import AiExplanationService
from app.models.entities import AiExplanation, User
from app.repositories.analysis_repository import get_analysis_run, get_chart
from app.services.audit_service import log_action


class AiService:
    def __init__(self) -> None:
        self.explanation_service = AiExplanationService()

    def explain_analysis(self, db: Session, analysis_run_id: int, user: User) -> AiExplanation:
        analysis_run = get_analysis_run(db, analysis_run_id)
        if not analysis_run:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis run not found")

        charts_payload = [
            {
                "id": chart.id,
                "chart_type": chart.chart_type.value,
                "title": chart.title,
            }
            for chart in analysis_run.charts
        ]
        explanation_text = self.explanation_service.generate_explanation(
            analysis_run.result_json or {},
            charts_payload,
            context=analysis_run.parameters_json,
        )
        explanation = AiExplanation(
            analysis_run_id=analysis_run.id,
            chart_id=None,
            prompt_json={"mode": "analysis", "analysis_run_id": analysis_run.id},
            explanation_text=explanation_text,
            status="completed",
        )
        db.add(explanation)
        log_action(db, user, "ai.explain_analysis", "AiExplanation", f"analysis:{analysis_run.id}")
        db.commit()
        db.refresh(explanation)
        return explanation

    def explain_chart(self, db: Session, chart_id: int, user: User) -> AiExplanation:
        chart = get_chart(db, chart_id)
        if not chart:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chart not found")
        explanation_text = self.explanation_service.generate_explanation(
            {"analysis_type": chart.chart_type.value, "summary": chart.data_json if isinstance(chart.data_json, list) else [chart.data_json]},
            [{"id": chart.id, "chart_type": chart.chart_type.value, "title": chart.title}],
        )
        explanation = AiExplanation(
            analysis_run_id=chart.analysis_run_id,
            chart_id=chart.id,
            prompt_json={"mode": "chart", "chart_id": chart.id},
            explanation_text=explanation_text,
            status="completed",
        )
        db.add(explanation)
        log_action(db, user, "ai.explain_chart", "AiExplanation", chart.id)
        db.commit()
        db.refresh(explanation)
        return explanation

    def get_explanation(self, db: Session, explanation_id: int) -> AiExplanation:
        explanation = db.get(AiExplanation, explanation_id)
        if not explanation:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Explanation not found")
        return explanation
