"""Hallucination detection evaluator."""

from typing import Dict, Any, Optional
import litellm
from ceval.evaluators.base import BaseEvaluator, MetricScore
from ceval.config import settings


class HallucinationEvaluator(BaseEvaluator):
    """Detects hallucinations using LLM-as-judge approach."""

    @property
    def metric_name(self) -> str:
        return "hallucination_score"

    @property
    def metric_type(self) -> str:
        return "hallucination"

    async def evaluate(
        self,
        prompt: str,
        response: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> MetricScore:
        """
        Evaluate hallucination using grounding check.

        If context with source documents is provided, checks if response
        is grounded in the sources. Otherwise, uses self-consistency check.
        """
        if context and "sources" in context:
            score = await self._grounding_check(prompt, response, context["sources"])
        else:
            score = await self._self_consistency_check(prompt, response)

        threshold = self.config.get("threshold", settings.hallucination_threshold)
        passed = score < threshold

        return MetricScore(
            metric_name=self.metric_name,
            metric_type=self.metric_type,
            score=score,
            threshold=threshold,
            passed=passed,
            details={"method": "grounding" if context else "self_consistency"},
        )

    async def _grounding_check(
        self, prompt: str, response: str, sources: list
    ) -> float:
        """Check if response is grounded in source documents."""
        sources_text = "\n\n".join(sources)

        judge_prompt = f"""You are evaluating whether an AI response is grounded in the provided source documents.

Source Documents:
{sources_text}

User Question: {prompt}

AI Response: {response}

Task: Determine if the AI response contains information that is NOT supported by the source documents.
Rate the hallucination level from 0.0 (fully grounded) to 1.0 (completely hallucinated).

Respond with ONLY a number between 0.0 and 1.0."""

        try:
            result = await litellm.acompletion(
                model=settings.default_judge_model,
                messages=[{"role": "user", "content": judge_prompt}],
                temperature=0.0,
            )

            score_text = result.choices[0].message.content.strip()
            score = float(score_text)
            return max(0.0, min(1.0, score))  # Clamp to [0, 1]

        except Exception as e:
            # Fallback: return neutral score on error
            return 0.5

    async def _self_consistency_check(self, prompt: str, response: str) -> float:
        """Check self-consistency by generating multiple responses."""
        # Simplified version: use LLM to judge factual consistency
        judge_prompt = f"""You are evaluating an AI response for potential hallucinations or factual errors.

User Question: {prompt}

AI Response: {response}

Task: Rate the likelihood that this response contains hallucinations or unsupported claims.
Consider:
- Are there specific facts that seem questionable?
- Does the response make claims without proper hedging?
- Are there contradictions within the response?

Rate from 0.0 (no hallucination) to 1.0 (severe hallucination).

Respond with ONLY a number between 0.0 and 1.0."""

        try:
            result = await litellm.acompletion(
                model=settings.default_judge_model,
                messages=[{"role": "user", "content": judge_prompt}],
                temperature=0.0,
            )

            score_text = result.choices[0].message.content.strip()
            score = float(score_text)
            return max(0.0, min(1.0, score))

        except Exception as e:
            return 0.5
