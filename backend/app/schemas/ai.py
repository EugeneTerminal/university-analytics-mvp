from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class AiExplanationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    analysis_run_id: int
    chart_id: int | None
    prompt_json: dict[str, Any]
    explanation_text: str
    status: str
    created_at: datetime
