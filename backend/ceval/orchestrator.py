"""Evaluation orchestrator - coordinates multiple evaluators."""

import uuid
from typing import Dict, Any, Optional, List
from datetime import datetime
from sqlalchemy.orm import Session

from ceval.evaluators import (
    BaseEvaluator,
    MetricScore,
    HallucinationEvaluator,
    ToxicityEvaluator,
    LatencyEvaluator,
    ComplianceEvaluator,
    DomainAccuracyEvaluator,
)
from ceval.db.models import EvaluationRun, MetricResult
from ceval.config import settings


class EvaluationOrchestrator:
    """Orchestrates evaluation across multiple metrics."""

    def __init__(self, db: Session, evaluators: Optional[List[BaseEvaluator]] = None):
        """
        Initialize orchestrator.

        Args:
            db: Database session
            evaluators: List of evaluators to run (defaults to all)
        """
        self.db = db
        self.evaluators = evaluators or self._get_default_evaluators()

    def _get_default_evaluators(self) -> List[BaseEvaluator]:
        """Get default set of evaluators."""
        return [
            HallucinationEvaluator(),
            ToxicityEvaluator(),
            LatencyEvaluator(),
            ComplianceEvaluator(),
            DomainAccuracyEvaluator(),
        ]

    async def evaluate(
        self,
        prompt: str,
        response: str,
        model_name: str,
        context: Optional[Dict[str, Any]] = None,
        domain: Optional[str] = None,
    ) -> EvaluationRun:
        """
        Run evaluation across all configured evaluators.

        Args:
            prompt: Input prompt
            response: LLM response
            model_name: Name of the model
            context: Optional context (sources, metadata, etc.)
            domain: Optional domain classification

        Returns:
            EvaluationRun with all metric results
        """
        # Create evaluation run
        run_id = str(uuid.uuid4())
        eval_run = EvaluationRun(
            run_id=run_id,
            prompt=prompt,
            response=response,
            model_name=model_name,
            domain=domain,
            context=context,
            status="running",
        )
        self.db.add(eval_run)
        self.db.commit()
        self.db.refresh(eval_run)

        try:
            # Run all evaluators
            metric_scores: List[MetricScore] = []
            for evaluator in self.evaluators:
                try:
                    score = await evaluator.evaluate(prompt, response, context)
                    metric_scores.append(score)
                except Exception as e:
                    # Log error but continue with other evaluators
                    print(f"Error in {evaluator.metric_name}: {e}")
                    continue

            # Store metric results
            for score in metric_scores:
                metric_result = MetricResult(
                    evaluation_run_id=eval_run.id,
                    metric_name=score.metric_name,
                    metric_type=score.metric_type,
                    score=score.score,
                    threshold=score.threshold,
                    passed=score.passed,
                    details=score.details,
                )
                self.db.add(metric_result)

            # Update evaluation run status
            eval_run.status = "completed"
            eval_run.completed_at = datetime.utcnow()

        except Exception as e:
            eval_run.status = "failed"
            eval_run.error_message = str(e)
            raise

        finally:
            self.db.commit()
            self.db.refresh(eval_run)

        return eval_run

    def get_evaluation(self, run_id: str) -> Optional[EvaluationRun]:
        """Get evaluation run by ID."""
        return (
            self.db.query(EvaluationRun)
            .filter(EvaluationRun.run_id == run_id)
            .first()
        )

    def get_recent_evaluations(
        self, limit: int = 100, domain: Optional[str] = None
    ) -> List[EvaluationRun]:
        """Get recent evaluation runs."""
        query = self.db.query(EvaluationRun).order_by(
            EvaluationRun.created_at.desc()
        )

        if domain:
            query = query.filter(EvaluationRun.domain == domain)

        return query.limit(limit).all()
