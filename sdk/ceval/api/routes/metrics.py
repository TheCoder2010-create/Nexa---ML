"""Metrics and drift analysis endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from ceval.api.schemas import DriftAnalysisResponse
from ceval.db import get_db
from ceval.drift import DriftDetector

router = APIRouter()


@router.get("/metrics/drift", response_model=DriftAnalysisResponse)
async def analyze_drift(
    metric_name: str = Query(..., description="Metric name to analyze"),
    domain: Optional[str] = Query(None, description="Domain filter"),
    model_name: Optional[str] = Query(None, description="Model filter"),
    window_hours: int = Query(24, description="Time window in hours"),
    db: Session = Depends(get_db),
):
    """
    Analyze drift for a specific metric.

    Compares current window vs baseline window to detect statistical drift.
    """
    detector = DriftDetector(db)

    try:
        result = detector.detect_drift(
            metric_name=metric_name,
            domain=domain,
            model_name=model_name,
            window_hours=window_hours,
        )

        return DriftAnalysisResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/summary")
async def get_metrics_summary(
    domain: Optional[str] = Query(None),
    model_name: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Get summary statistics for all metrics."""
    from ceval.db.models import MetricResult, EvaluationRun
    from sqlalchemy import func

    query = db.query(
        MetricResult.metric_name,
        func.avg(MetricResult.score).label("avg_score"),
        func.stddev(MetricResult.score).label("std_score"),
        func.count(MetricResult.id).label("count"),
    ).join(EvaluationRun)

    if domain:
        query = query.filter(EvaluationRun.domain == domain)

    if model_name:
        query = query.filter(EvaluationRun.model_name == model_name)

    results = query.group_by(MetricResult.metric_name).all()

    return [
        {
            "metric_name": r.metric_name,
            "avg_score": float(r.avg_score) if r.avg_score else 0.0,
            "std_score": float(r.std_score) if r.std_score else 0.0,
            "count": r.count,
        }
        for r in results
    ]
