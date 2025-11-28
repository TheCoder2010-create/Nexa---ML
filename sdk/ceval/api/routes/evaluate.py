"""Evaluation endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ceval.api.schemas import EvaluateRequest, EvaluationResponse, MetricResultSchema
from ceval.db import get_db, EvaluationRun
from ceval.orchestrator import EvaluationOrchestrator

router = APIRouter()


@router.post("/evaluate", response_model=EvaluationResponse)
async def create_evaluation(
    request: EvaluateRequest,
    db: Session = Depends(get_db),
):
    """
    Submit an evaluation request.

    This endpoint evaluates an LLM response across multiple metrics:
    - Hallucination detection
    - Toxicity scoring
    - Compliance checking
    - Latency tracking
    - Domain-specific accuracy
    """
    orchestrator = EvaluationOrchestrator(db)

    try:
        eval_run = await orchestrator.evaluate(
            prompt=request.prompt,
            response=request.response,
            model_name=request.model_name,
            context=request.context,
            domain=request.domain,
        )

        # Convert to response schema
        metrics = [
            MetricResultSchema.model_validate(m) for m in eval_run.metrics
        ]

        return EvaluationResponse(
            run_id=eval_run.run_id,
            status=eval_run.status,
            prompt=eval_run.prompt,
            response=eval_run.response,
            model_name=eval_run.model_name,
            domain=eval_run.domain,
            metrics=metrics,
            created_at=eval_run.created_at,
            completed_at=eval_run.completed_at,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/evaluate/{run_id}", response_model=EvaluationResponse)
async def get_evaluation(
    run_id: str,
    db: Session = Depends(get_db),
):
    """Get evaluation results by run ID."""
    orchestrator = EvaluationOrchestrator(db)
    eval_run = orchestrator.get_evaluation(run_id)

    if not eval_run:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    metrics = [MetricResultSchema.model_validate(m) for m in eval_run.metrics]

    return EvaluationResponse(
        run_id=eval_run.run_id,
        status=eval_run.status,
        prompt=eval_run.prompt,
        response=eval_run.response,
        model_name=eval_run.model_name,
        domain=eval_run.domain,
        metrics=metrics,
        created_at=eval_run.created_at,
        completed_at=eval_run.completed_at,
    )


@router.get("/evaluations", response_model=List[EvaluationResponse])
async def list_evaluations(
    limit: int = 100,
    domain: str = None,
    db: Session = Depends(get_db),
):
    """List recent evaluations."""
    orchestrator = EvaluationOrchestrator(db)
    eval_runs = orchestrator.get_recent_evaluations(limit=limit, domain=domain)

    results = []
    for eval_run in eval_runs:
        metrics = [MetricResultSchema.model_validate(m) for m in eval_run.metrics]
        results.append(
            EvaluationResponse(
                run_id=eval_run.run_id,
                status=eval_run.status,
                prompt=eval_run.prompt,
                response=eval_run.response,
                model_name=eval_run.model_name,
                domain=eval_run.domain,
                metrics=metrics,
                created_at=eval_run.created_at,
                completed_at=eval_run.completed_at,
            )
        )

    return results
