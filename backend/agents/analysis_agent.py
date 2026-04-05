from __future__ import annotations

import random

import pandas as pd

from .llm import generate_structured_output
from .schemas import AnalysisOutput


def _simple_analysis(df: pd.DataFrame, prompt: str, simulate_failure: bool) -> AnalysisOutput:
    insights: list[str] = []
    anomalies: list[str] = []
    correlations: list[str] = []

    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    for col in numeric_cols[:3]:
        insights.append(f"{col} average is {df[col].mean():.2f}.")

    if "date" in [c.lower() for c in df.columns] and numeric_cols:
        date_col = next(c for c in df.columns if c.lower() == "date")
        metric_col = numeric_cols[0]
        sorted_df = df.sort_values(date_col)
        if len(sorted_df) >= 2:
            delta = sorted_df[metric_col].iloc[-1] - sorted_df[metric_col].iloc[0]
            trend = "increased" if delta >= 0 else "decreased"
            insights.append(f"{metric_col} {trend} by {abs(delta):.2f} from first to last date.")

    for col in numeric_cols[:2]:
        if df[col].std() > 0:
            z = (df[col] - df[col].mean()).abs() / df[col].std()
            outliers = int((z > 2.5).sum())
            if outliers > 0:
                anomalies.append(f"{outliers} potential outliers detected in {col}.")

    if len(numeric_cols) >= 2:
        corr = df[numeric_cols[0]].corr(df[numeric_cols[1]])
        if pd.notna(corr):
            correlations.append(
                f"{numeric_cols[0]} and {numeric_cols[1]} correlation is {corr:.2f}."
            )

    if simulate_failure and random.random() < 0.8:
        fake = "Simulated hallucination: region is strongly correlated (0.97) with revenue."
        correlations.append(fake)

    if not insights:
        insights.append("No strong numeric signal found; dataset may be categorical-heavy.")

    return AnalysisOutput(
        insights=insights,
        anomalies=anomalies,
        correlations=correlations,
        confidence=0.69 if simulate_failure else 0.9,
    )


def run_analysis_agent(df: pd.DataFrame, prompt: str, simulate_failure: bool = False) -> AnalysisOutput:
    fallback = _simple_analysis(df=df, prompt=prompt, simulate_failure=simulate_failure)

    llm_output = generate_structured_output(
        schema_model=AnalysisOutput,
        system_prompt=(
            "You are analysis_agent. Analyze tabular data based on the user prompt. "
            "Only claim correlations supported by provided stats."
        ),
        user_payload={
            "prompt": prompt,
            "columns": [str(c) for c in df.columns],
            "sample_rows": df.head(12).fillna("").to_dict(orient="records"),
            "describe": df.describe(include="all").fillna("").to_dict(),
            "simulate_failure": simulate_failure,
            "fallback": fallback.model_dump(),
        },
    )

    return llm_output or fallback
