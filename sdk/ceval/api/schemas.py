"""Pydantic schemas for API requests and responses."""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class EvaluateRequest(BaseModel):
    """Request schema for evaluation."""

    prompt: str = Field(..., description="Input prompt sent to LLM")
    response: str = Field(..., description="LLM response to evaluate")
    model_name: str = Field(..., description="Name of the LLM model")
    context: Optional[Dict[str, Any]] = Field(
        None, description="Optional context (sources, metadata, latency)"
    )
    domain: Optional[str] = Field(None, description="Domain classification")


class MetricResultSchema(BaseModel):
    """Schema for metric result."""

    metric_name: str
    metric_type: str
    score: float
    threshold: Optional[float] = None
    passed: Optional[bool] = None
    details: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True


class EvaluationResponse(BaseModel):
    """Response schema for evaluation."""

    run_id: str
    status: str
    prompt: str
    response: str
    model_name: str
    domain: Optional[str] = None
    metrics: List[MetricResultSchema]
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DriftAnalysisResponse(BaseModel):
    """Response schema for drift analysis."""

    metric_name: str
    drift_detected: bool
    z_score: Optional[float] = None
    kl_divergence: Optional[float] = None
    current_mean: Optional[float] = None
    baseline_mean: Optional[float] = None
    current_sample_size: int
    baseline_sample_size: int


class AlertSchema(BaseModel):
    """Schema for alert."""

    alert_id: str
    alert_type: str
    severity: str
    metric_name: str
    trigger_value: float
    threshold_value: Optional[float] = None
    domain: Optional[str] = None
    model_name: Optional[str] = None
    message: str
    status: str
    created_at: datetime
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True
