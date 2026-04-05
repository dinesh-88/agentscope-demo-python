from __future__ import annotations

from .llm import generate_structured_output
from .schemas import AnalysisOutput, VisualizationOutput


def run_visualization_agent(analysis: AnalysisOutput, columns: list[str]) -> VisualizationOutput:
    fallback_charts = []
    if "date" in [c.lower() for c in columns] and "revenue" in [c.lower() for c in columns]:
        date_col = next(c for c in columns if c.lower() == "date")
        rev_col = next(c for c in columns if c.lower() == "revenue")
        fallback_charts.append({"type": "line", "x": date_col, "y": rev_col})
    elif len(columns) >= 2:
        fallback_charts.append({"type": "bar", "x": columns[0], "y": columns[1]})

    fallback = VisualizationOutput(charts=fallback_charts, confidence=0.87 if fallback_charts else 0.6)

    llm_output = generate_structured_output(
        schema_model=VisualizationOutput,
        system_prompt=(
            "You are visualization_agent. Recommend minimal chart specs from analysis. "
            "Use only available columns."
        ),
        user_payload={
            "columns": columns,
            "analysis": analysis.model_dump(),
            "fallback": fallback.model_dump(),
        },
    )

    return llm_output or fallback
