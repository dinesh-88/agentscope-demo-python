from __future__ import annotations

from .llm import generate_structured_output
from .schemas import AnalysisOutput, CriticOutput


def run_critic_agent(analysis: AnalysisOutput) -> CriticOutput:
    issues: list[str] = []

    if any("hallucination" in c.lower() for c in analysis.correlations):
        issues.append("Detected hallucinated or unsupported correlation statement.")

    if len(analysis.insights) == 0:
        issues.append("No insights produced by analysis_agent.")

    if len(analysis.correlations) == 0:
        issues.append("No correlation findings were produced.")

    validity_score = max(0.0, 1.0 - (0.25 * len(issues)))
    fallback = CriticOutput(
        issues=issues,
        validity_score=validity_score,
        confidence=0.82 if issues else 0.92,
    )

    llm_output = generate_structured_output(
        schema_model=CriticOutput,
        system_prompt=(
            "You are critic_agent. Evaluate reliability of analysis and list concrete issues. "
            "Be strict about unsupported claims."
        ),
        user_payload={"analysis": analysis.model_dump(), "fallback": fallback.model_dump()},
    )

    return llm_output or fallback
