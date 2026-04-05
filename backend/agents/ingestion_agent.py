from __future__ import annotations

import random

import pandas as pd

from .llm import generate_structured_output
from .schemas import IngestionOutput


def run_ingestion_agent(df: pd.DataFrame, simulate_failure: bool = False) -> tuple[IngestionOutput, pd.DataFrame]:
    working_df = df.copy()
    issues: list[str] = []

    if simulate_failure and len(working_df.columns) > 1 and random.random() < 0.8:
        dropped = random.choice(list(working_df.columns))
        working_df = working_df.drop(columns=[dropped])
        issues.append(f"Simulated failure: dropped column '{dropped}'.")

    missing_cells = int(working_df.isna().sum().sum())
    if missing_cells > 0:
        issues.append(f"Detected {missing_cells} missing cell values.")

    fallback = IngestionOutput(
        columns=[str(c) for c in working_df.columns],
        summary=f"Loaded {len(working_df)} rows and {len(working_df.columns)} columns.",
        issues=issues,
        confidence=0.78 if issues else 0.92,
    )

    llm_output = generate_structured_output(
        schema_model=IngestionOutput,
        system_prompt=(
            "You are ingestion_agent. Profile CSV table metadata and quality issues. "
            "Keep output concise and factual."
        ),
        user_payload={
            "columns": [str(c) for c in working_df.columns],
            "shape": working_df.shape,
            "sample_rows": working_df.head(5).fillna("").to_dict(orient="records"),
            "known_issues": issues,
        },
    )

    return (llm_output or fallback), working_df
