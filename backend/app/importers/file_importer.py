from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from app.importers.base import FileImportResult


class FileImporter:
    supported_extensions = {".csv", ".xlsx", ".json"}

    def read_dataframe(self, file_path: str | Path) -> pd.DataFrame:
        path = Path(file_path)
        suffix = path.suffix.lower()
        if suffix == ".csv":
            return pd.read_csv(path)
        if suffix == ".xlsx":
            return pd.read_excel(path)
        if suffix == ".json":
            return pd.read_json(path)
        raise ValueError(f"Unsupported file type: {suffix}")

    def import_file(self, file_path: str | Path) -> FileImportResult:
        dataframe = self.read_dataframe(file_path)
        if dataframe.empty:
            raise ValueError("The uploaded file does not contain rows.")

        normalized = self._normalize_dataframe(dataframe)
        schema = self._infer_schema(normalized)
        preview = self._to_serializable_records(normalized.head(20))
        validation_summary = self._build_validation_summary(normalized, schema)
        period_start, period_end = self._extract_period_bounds(normalized)

        return FileImportResult(
            dataframe=normalized,
            schema=schema,
            preview=preview,
            row_count=int(len(normalized)),
            validation_summary=validation_summary,
            period_start=period_start,
            period_end=period_end,
        )

    def _normalize_dataframe(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        normalized = dataframe.copy()
        normalized.columns = [str(column).strip() for column in normalized.columns]
        for column in normalized.columns:
            if normalized[column].dtype == "object":
                normalized[column] = normalized[column].where(normalized[column].notna(), None)
        return normalized

    def _infer_schema(self, dataframe: pd.DataFrame) -> dict[str, Any]:
        fields: list[dict[str, Any]] = []
        for column in dataframe.columns:
            series = dataframe[column]
            fields.append(
                {
                    "name": column,
                    "dtype": str(series.dtype),
                    "nullable": bool(series.isnull().any()),
                    "sample_values": [self._serialize_value(value) for value in series.head(3).tolist()],
                }
            )
        return {"fields": fields}

    def _build_validation_summary(self, dataframe: pd.DataFrame, schema: dict[str, Any]) -> dict[str, Any]:
        missing_values = {column: int(dataframe[column].isnull().sum()) for column in dataframe.columns}
        duplicate_rows = int(dataframe.duplicated().sum())
        recommended_columns = [
            "period",
            "department",
            "activity_type",
            "indicator_name",
            "indicator_value",
            "unit",
            "funding_source",
        ]
        existing_columns = set(dataframe.columns)
        missing_recommended = [column for column in recommended_columns if column not in existing_columns]
        numeric_columns = [column for column in dataframe.columns if pd.api.types.is_numeric_dtype(dataframe[column])]

        return {
            "columns": [field["name"] for field in schema["fields"]],
            "inferred_types": {field["name"]: field["dtype"] for field in schema["fields"]},
            "missing_values": missing_values,
            "duplicate_rows": duplicate_rows,
            "missing_recommended_columns": missing_recommended,
            "numeric_columns": numeric_columns,
            "warnings": self._build_warnings(missing_recommended, duplicate_rows, numeric_columns),
        }

    def _build_warnings(self, missing_recommended: list[str], duplicate_rows: int, numeric_columns: list[str]) -> list[str]:
        warnings: list[str] = []
        if missing_recommended:
            warnings.append(
                "Some recommended columns for demo analytics are missing: " + ", ".join(missing_recommended)
            )
        if duplicate_rows:
            warnings.append(f"Found {duplicate_rows} duplicate rows.")
        if not numeric_columns:
            warnings.append("No numeric columns found. Analytics will be limited.")
        return warnings

    def _extract_period_bounds(self, dataframe: pd.DataFrame) -> tuple[str | None, str | None]:
        if "period" not in dataframe.columns:
            return None, None
        series = dataframe["period"].dropna().astype(str)
        if series.empty:
            return None, None
        return series.min(), series.max()

    def _to_serializable_records(self, dataframe: pd.DataFrame) -> list[dict[str, Any]]:
        records = dataframe.to_dict(orient="records")
        return [{key: self._serialize_value(value) for key, value in row.items()} for row in records]

    def _serialize_value(self, value: Any) -> Any:
        if pd.isna(value):
            return None
        if hasattr(value, "isoformat"):
            try:
                return value.isoformat()
            except TypeError:
                return str(value)
        if isinstance(value, (int, float, str, bool)) or value is None:
            return value
        return str(value)
