from __future__ import annotations

from typing import Any

import pandas as pd

from app.models.entities import AnalysisType, ChartType


class AnalyticsEngine:
    def run(self, dataframe: pd.DataFrame, analysis_type: AnalysisType, parameters: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        prepared = self._prepare_dataframe(dataframe)
        filtered = self._apply_filters(prepared, parameters)

        if filtered.empty:
            raise ValueError("No data remained after applying the selected filters.")

        handler_map = {
            AnalysisType.aggregation: self._run_aggregation,
            AnalysisType.dynamics: self._run_dynamics,
            AnalysisType.comparison: self._run_comparison,
            AnalysisType.deviations: self._run_deviations,
            AnalysisType.kpi: self._run_kpi,
            AnalysisType.mixed: self._run_mixed,
        }
        return handler_map[analysis_type](filtered, parameters)

    def _prepare_dataframe(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        prepared = dataframe.copy()
        if "indicator_value" in prepared.columns:
            prepared["indicator_value"] = pd.to_numeric(prepared["indicator_value"], errors="coerce").fillna(0)
        if "period" in prepared.columns:
            prepared["period"] = prepared["period"].astype(str)
        return prepared

    def _apply_filters(self, dataframe: pd.DataFrame, parameters: dict[str, Any]) -> pd.DataFrame:
        filtered = dataframe.copy()
        period_start = parameters.get("period_start")
        period_end = parameters.get("period_end")
        if period_start and "period" in filtered.columns:
            filtered = filtered[filtered["period"] >= str(period_start)]
        if period_end and "period" in filtered.columns:
            filtered = filtered[filtered["period"] <= str(period_end)]

        for column in ["department", "activity_type", "indicator_name"]:
            value = parameters.get(column)
            if value and column in filtered.columns:
                if isinstance(value, list):
                    filtered = filtered[filtered[column].isin(value)]
                else:
                    filtered = filtered[filtered[column] == value]

        return filtered

    def _run_aggregation(self, dataframe: pd.DataFrame, parameters: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        grouping = [column for column in parameters.get("group_by", ["department", "activity_type", "indicator_name"]) if column in dataframe.columns]
        if not grouping:
            grouping = [dataframe.columns[0]]

        summary = (
            dataframe.groupby(grouping, dropna=False)["indicator_value"]
            .agg(["sum", "mean", "min", "max", "count"])
            .reset_index()
            .sort_values("sum", ascending=False)
        )
        records = self._records(summary)
        result = {
            "analysis_type": "aggregation",
            "group_by": grouping,
            "summary": records,
            "totals": {
                "rows": int(len(dataframe)),
                "sum": float(summary["sum"].sum()) if not summary.empty else 0.0,
                "max_group": records[0] if records else None,
            },
        }
        chart_key = grouping[0]
        charts = [
            self._chart(
                ChartType.pie,
                "Structure by " + chart_key,
                [{"name": row[chart_key], "value": row["sum"]} for row in records[:10]],
                {"nameKey": "name", "valueKey": "value"},
            ),
            self._chart(ChartType.table, "Aggregation table", records, {"columns": list(summary.columns)}),
        ]
        return result, charts

    def _run_dynamics(self, dataframe: pd.DataFrame, parameters: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        if "period" not in dataframe.columns:
            raise ValueError("The dataset does not contain a 'period' column required for dynamics analysis.")
        summary = dataframe.groupby("period", dropna=False)["indicator_value"].sum().reset_index().sort_values("period")
        summary["previous_value"] = summary["indicator_value"].shift(1)
        summary["change"] = summary["indicator_value"] - summary["previous_value"].fillna(0)
        summary["change_pct"] = (
            summary["change"] / summary["previous_value"].replace({0: pd.NA})
        ).fillna(0).round(4)
        records = self._records(summary)
        result = {
            "analysis_type": "dynamics",
            "summary": records,
            "trend": {
                "first_period": records[0] if records else None,
                "last_period": records[-1] if records else None,
            },
        }
        charts = [
            self._chart(
                ChartType.line,
                "Indicator dynamics by period",
                records,
                {"xKey": "period", "series": ["indicator_value", "change"]},
            ),
            self._chart(ChartType.table, "Dynamics table", records, {"columns": list(summary.columns)}),
        ]
        return result, charts

    def _run_comparison(self, dataframe: pd.DataFrame, parameters: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        if "department" not in dataframe.columns:
            raise ValueError("The dataset does not contain a 'department' column required for comparison.")
        summary = (
            dataframe.groupby("department", dropna=False)["indicator_value"]
            .agg(["sum", "mean", "count"])
            .reset_index()
            .sort_values("sum", ascending=False)
        )
        records = self._records(summary)
        result = {"analysis_type": "comparison", "summary": records}
        charts = [
            self._chart(
                ChartType.bar,
                "Department comparison",
                [{"name": row["department"], "value": row["sum"]} for row in records],
                {"nameKey": "name", "valueKey": "value"},
            ),
            self._chart(ChartType.table, "Comparison table", records, {"columns": list(summary.columns)}),
        ]
        return result, charts

    def _run_deviations(self, dataframe: pd.DataFrame, parameters: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        grouping = [column for column in ["department", "indicator_name"] if column in dataframe.columns]
        if not grouping:
            grouping = [dataframe.columns[0]]
        threshold = float(parameters.get("deviation_threshold", 20))
        summary = dataframe.groupby(grouping, dropna=False)["indicator_value"].sum().reset_index()
        mean_value = summary["indicator_value"].mean()
        summary["deviation_pct"] = ((summary["indicator_value"] - mean_value) / mean_value * 100).fillna(0).round(2) if mean_value else 0
        deviations = summary[summary["deviation_pct"].abs() >= threshold].sort_values("deviation_pct", ascending=False)
        records = self._records(deviations if not deviations.empty else summary)
        result = {
            "analysis_type": "deviations",
            "threshold": threshold,
            "mean_value": float(mean_value) if mean_value else 0.0,
            "summary": records,
        }
        label_key = grouping[0]
        charts = [
            self._chart(
                ChartType.bar,
                "Deviation overview",
                [{"name": row[label_key], "value": row["deviation_pct"]} for row in records],
                {"nameKey": "name", "valueKey": "value", "unit": "%"},
            ),
            self._chart(ChartType.table, "Deviation table", records, {"columns": list((deviations if not deviations.empty else summary).columns)}),
        ]
        return result, charts

    def _run_kpi(self, dataframe: pd.DataFrame, parameters: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        metrics: list[dict[str, Any]] = []
        indicator_sums = {}
        if {"indicator_name", "indicator_value"}.issubset(dataframe.columns):
            indicator_sums = dataframe.groupby("indicator_name")["indicator_value"].sum().to_dict()

        students = indicator_sums.get("students_count")
        expenses = indicator_sums.get("expenses")
        income = indicator_sums.get("income")
        teacher_load = indicator_sums.get("teacher_load")
        staff_count = indicator_sums.get("staff_count")

        metrics.append({"label": "Total indicator value", "value": round(float(dataframe["indicator_value"].sum()), 2)})
        metrics.append({"label": "Average indicator value", "value": round(float(dataframe["indicator_value"].mean()), 2)})
        if students and expenses:
            metrics.append({"label": "Expenses per student", "value": round(float(expenses / students), 2)})
        if students and income:
            metrics.append({"label": "Income per student", "value": round(float(income / students), 2)})
        if teacher_load and staff_count:
            metrics.append({"label": "Load per staff member", "value": round(float(teacher_load / staff_count), 2)})

        result = {"analysis_type": "kpi", "summary": metrics}
        charts = [
            self._chart(ChartType.kpi, "KPI cards", metrics, {"labelKey": "label", "valueKey": "value"}),
            self._chart(ChartType.table, "KPI table", metrics, {"columns": ["label", "value"]}),
        ]
        return result, charts

    def _run_mixed(self, dataframe: pd.DataFrame, parameters: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        aggregation_result, aggregation_charts = self._run_aggregation(dataframe, parameters)
        charts = list(aggregation_charts)
        result = {"analysis_type": "mixed", "sections": {"aggregation": aggregation_result}}
        if "period" in dataframe.columns:
            dynamics_result, dynamics_charts = self._run_dynamics(dataframe, parameters)
            result["sections"]["dynamics"] = dynamics_result
            charts.extend(dynamics_charts[:1])
        return result, charts

    def _chart(self, chart_type: ChartType, title: str, data: list[dict[str, Any]] | dict[str, Any], config: dict[str, Any]) -> dict[str, Any]:
        return {
            "chart_type": chart_type,
            "title": title,
            "data_json": data,
            "config_json": config,
        }

    def _records(self, dataframe: pd.DataFrame) -> list[dict[str, Any]]:
        return [
            {key: self._serialize_value(value) for key, value in record.items()}
            for record in dataframe.to_dict(orient="records")
        ]

    def _serialize_value(self, value: Any) -> Any:
        if pd.isna(value):
            return None
        if isinstance(value, float):
            return round(value, 4)
        return value
