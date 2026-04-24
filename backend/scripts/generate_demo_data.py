from pathlib import Path

import pandas as pd


def build_demo_dataset() -> pd.DataFrame:
    rows = []
    periods = ["2024-Q1", "2024-Q2", "2024-Q3", "2024-Q4"]
    departments = ["Engineering", "Economics", "Humanities", "Admissions"]
    activity_types = ["finance", "education", "staff"]
    indicators = [
        ("students_count", "people"),
        ("income", "rub"),
        ("expenses", "rub"),
        ("teacher_load", "hours"),
        ("average_grade", "points"),
        ("budget_execution", "percent"),
        ("staff_count", "people"),
    ]
    funding_sources = ["budget", "grant", "commercial"]

    seed = 100
    for period in periods:
        for department in departments:
            for activity_type in activity_types:
                for offset, (indicator_name, unit) in enumerate(indicators):
                    rows.append(
                        {
                            "period": period,
                            "department": department,
                            "activity_type": activity_type,
                            "indicator_name": indicator_name,
                            "indicator_value": seed + offset * 17,
                            "unit": unit,
                            "funding_source": funding_sources[offset % len(funding_sources)],
                        }
                    )
                seed += 13
    return pd.DataFrame(rows)


if __name__ == "__main__":
    output_path = Path(__file__).resolve().parents[2] / "demo_data" / "university_indicators.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    build_demo_dataset().to_csv(output_path, index=False)
    print(f"Generated demo dataset at {output_path}")
