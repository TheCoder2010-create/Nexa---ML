"""Latency tracking evaluator."""

from typing import Dict, Any, Optional
from datetime import datetime
from ceval.evaluators.base import BaseEvaluator, MetricScore
from ceval.config import settings


class LatencyEvaluator(BaseEvaluator):
    """Tracks LLM response latency."""

    @property
    def metric_name(self) -> str:
        return "latency_ms"

    @property
    def metric_type(self) -> str:
        return "latency"

    async def evaluate(
        self,
        prompt: str,
        response: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> MetricScore:
        """
        Extract latency from context metadata.

        Expected context format:
        {
            "latency_ms": 1234,
            "ttft_ms": 100,  # Time to first token (optional)
        }
        """
        if not context or "latency_ms" not in context:
            # If latency not provided, return neutral score
            return MetricScore(
                metric_name=self.metric_name,
                metric_type=self.metric_type,
                score=0.0,
                details={"error": "latency_ms not provided in context"},
            )

        latency_ms = context["latency_ms"]
        threshold = self.config.get("threshold", settings.latency_threshold_ms)
        passed = latency_ms < threshold

        details = {"latency_ms": latency_ms}
        if "ttft_ms" in context:
            details["ttft_ms"] = context["ttft_ms"]

        return MetricScore(
            metric_name=self.metric_name,
            metric_type=self.metric_type,
            score=latency_ms,
            threshold=threshold,
            passed=passed,
            details=details,
        )
