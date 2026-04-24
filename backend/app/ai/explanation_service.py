from __future__ import annotations

from typing import Any


class AiExplanationService:
    def generate_explanation(
        self,
        analysis_result: dict[str, Any],
        charts: list[dict[str, Any]],
        context: dict[str, Any] | None = None,
    ) -> str:
        context = context or {}
        analysis_type = analysis_result.get("analysis_type", "analysis")
        lines = [
            f"Performed {analysis_type} analysis on aggregated dataset results.",
        ]

        top_points = self._extract_points(analysis_result)
        if top_points:
            lines.append(top_points)

        if charts:
            lines.append(f"Prepared {len(charts)} visualization object(s) for dashboard review.")

        if context.get("deviation_threshold") is not None:
            lines.append(
                f"Deviation threshold was set to {context['deviation_threshold']} percent for anomaly screening."
            )

        lines.append(
            "The conclusion is informational and analytical in nature and requires expert validation before management decisions."
        )
        return " ".join(lines)

    def _extract_points(self, analysis_result: dict[str, Any]) -> str:
        summary = analysis_result.get("summary")
        if isinstance(summary, list) and summary:
            first = summary[0]
            last = summary[-1]
            return f"Highest observed aggregate: {first}. Lowest or last observed point: {last}."

        sections = analysis_result.get("sections", {})
        aggregation = sections.get("aggregation", {})
        totals = aggregation.get("totals", {})
        max_group = totals.get("max_group")
        if max_group:
            return f"The leading aggregate segment is {max_group}."

        return "The result contains summarized indicators suitable for managerial review."
