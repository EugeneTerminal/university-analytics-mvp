from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass
class FileImportResult:
    dataframe: pd.DataFrame
    schema: dict[str, Any]
    preview: list[dict[str, Any]]
    row_count: int
    validation_summary: dict[str, Any]
    period_start: str | None
    period_end: str | None
