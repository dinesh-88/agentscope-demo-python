from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class IngestionOutput(BaseModel):
    columns: list[str]
    summary: str
    issues: list[str]
    confidence: float = Field(ge=0.0, le=1.0)


class AnalysisOutput(BaseModel):
    insights: list[str]
    anomalies: list[str]
    correlations: list[str]
    confidence: float = Field(ge=0.0, le=1.0)


class ChartSpec(BaseModel):
    type: Literal["line", "bar"]
    x: str
    y: str


class VisualizationOutput(BaseModel):
    charts: list[ChartSpec]
    confidence: float = Field(ge=0.0, le=1.0)


class NarratorOutput(BaseModel):
    summary: str
    confidence: float = Field(ge=0.0, le=1.0)


class CriticOutput(BaseModel):
    issues: list[str]
    validity_score: float = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)


class RootCauseOutput(BaseModel):
    root_cause: str
    failed_agent: str
    impact: str
    confidence: float = Field(ge=0.0, le=1.0)


class AgentSpan(BaseModel):
    agent: str
    input: dict[str, Any]
    output: dict[str, Any]
    confidence: float = Field(ge=0.0, le=1.0)
    status: Literal["success", "warning", "error"]
    timestamp: str


class AnalyzeResponse(BaseModel):
    insights: list[str]
    summary: str
    charts: list[ChartSpec]
    trace_id: str
    critic_issues: list[str]
    agent_confidence: dict[str, float]
