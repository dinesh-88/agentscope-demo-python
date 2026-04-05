from __future__ import annotations

from .llm import generate_structured_output
from .schemas import AnalysisOutput, NarratorOutput


def run_narrator_agent(analysis: AnalysisOutput) -> NarratorOutput:
    first_insight = analysis.insights[0] if analysis.insights else "No core insight generated."
    fallback = NarratorOutput(
        summary=(
            f"Key finding: {first_insight} "
            f"Detected {len(analysis.anomalies)} anomalies and {len(analysis.correlations)} correlations."
        ),
        confidence=0.9,
    )

    llm_output = generate_structured_output(
        schema_model=NarratorOutput,
        system_prompt="You are narrator_agent. Produce a concise executive summary of analysis.",
        user_payload={"analysis": analysis.model_dump(), "fallback": fallback.model_dump()},
    )

    return llm_output or fallback
