"""Base evaluator interface."""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pydantic import BaseModel


class MetricScore(BaseModel):
    """Standard metric score output."""

    metric_name: str
    metric_type: str
    score: float
    threshold: Optional[float] = None
    passed: Optional[bool] = None
    details: Optional[Dict[str, Any]] = None


class BaseEvaluator(ABC):
    """Abstract base class for all evaluators."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize evaluator with optional configuration."""
        self.config = config or {}

    @abstractmethod
    async def evaluate(
        self,
        prompt: str,
        response: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> MetricScore:
        """
        Evaluate the LLM response.

        Args:
            prompt: The input prompt sent to the LLM
            response: The LLM's response
            context: Optional context (e.g., source documents, metadata)

        Returns:
            MetricScore with evaluation results
        """
        pass

    @property
    @abstractmethod
    def metric_name(self) -> str:
        """Return the name of this metric."""
        pass

    @property
    @abstractmethod
    def metric_type(self) -> str:
        """Return the type of this metric (e.g., 'hallucination', 'toxicity')."""
        pass
