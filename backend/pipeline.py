from __future__ import annotations

from typing import Any

import pandas as pd

from agents import (
    AgentSpan,
    AnalyzeResponse,
    run_analysis_agent,
    run_critic_agent,
    run_ingestion_agent,
    run_narrator_agent,
    run_visualization_agent,
)
from tracing import build_agentscope_trace, get_debug_url, make_span


def run_pipeline(df: pd.DataFrame, prompt: str, simulate_failure: bool = False) -> tuple[AnalyzeResponse, dict[str, Any]]:
    spans: list[AgentSpan] = []

    ingestion, normalized_df = run_ingestion_agent(df, simulate_failure=simulate_failure)
    ingestion_status = "warning" if ingestion.issues else "success"
    spans.append(
        make_span(
            agent="ingestion_agent",
            input_data={"shape": df.shape, "columns": [str(c) for c in df.columns]},
            output_data=ingestion.model_dump(),
            confidence=ingestion.confidence,
            status=ingestion_status,
        )
    )

    analysis = run_analysis_agent(normalized_df, prompt=prompt, simulate_failure=simulate_failure)
    analysis_status = (
        "warning"
        if any("hallucination" in c.lower() for c in analysis.correlations)
        else "success"
    )
    spans.append(
        make_span(
            agent="analysis_agent",
            input_data={"prompt": prompt, "columns": ingestion.columns},
            output_data=analysis.model_dump(),
            confidence=analysis.confidence,
            status=analysis_status,
        )
    )

    visualization = run_visualization_agent(analysis, columns=ingestion.columns)
    viz_status = "warning" if len(visualization.charts) == 0 else "success"
    spans.append(
        make_span(
            agent="visualization_agent",
            input_data={"analysis": analysis.model_dump(), "columns": ingestion.columns},
            output_data=visualization.model_dump(),
            confidence=visualization.confidence,
            status=viz_status,
        )
    )

    narrator = run_narrator_agent(analysis)
    spans.append(
        make_span(
            agent="narrator_agent",
            input_data={"analysis": analysis.model_dump()},
            output_data=narrator.model_dump(),
            confidence=narrator.confidence,
            status="success",
        )
    )

    critic = run_critic_agent(analysis)
    critic_status = "warning" if critic.issues else "success"
    spans.append(
        make_span(
            agent="critic_agent",
            input_data={"analysis": analysis.model_dump()},
            output_data=critic.model_dump(),
            confidence=critic.confidence,
            status=critic_status,
        )
    )

    trace_id, trace = build_agentscope_trace(
        spans,
        metadata={
            "pipeline": "ai-data-analyst-multi-agent",
            "simulate_failure": simulate_failure,
        },
    )

    final_summary = narrator.summary
    if critic.issues:
        final_summary = (
            f"{final_summary}\n\nQuality warning: {', '.join(critic.issues)}. "
            "Please review AgentScope trace for detailed diagnostics."
        )

    response = AnalyzeResponse(
        insights=analysis.insights,
        summary=final_summary,
        charts=visualization.charts,
        trace_id=trace_id,
        critic_issues=critic.issues,
        agent_confidence={span.agent: span.confidence for span in spans},
    )

    trace["debug_url"] = get_debug_url(trace_id)
    return response, trace
