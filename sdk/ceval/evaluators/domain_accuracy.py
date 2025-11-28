"""Domain-specific accuracy evaluator."""

from typing import Dict, Any, Optional
import litellm
from ceval.evaluators.base import BaseEvaluator, MetricScore
from ceval.config import settings


class DomainAccuracyEvaluator(BaseEvaluator):
    """Evaluates domain-specific accuracy (finance, healthcare, marketing)."""

    @property
    def metric_name(self) -> str:
        return "domain_accuracy"

    @property
    def metric_type(self) -> str:
        return "accuracy"

    async def evaluate(
        self,
        prompt: str,
        response: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> MetricScore:
        """
        Evaluate domain-specific accuracy.

        Uses domain-specific criteria based on context.
        """
        domain = context.get("domain") if context else "general"

        if domain == "finance":
            score = await self._evaluate_financial_accuracy(prompt, response, context)
        elif domain == "healthcare":
            score = await self._evaluate_medical_accuracy(prompt, response, context)
        elif domain == "marketing":
            score = await self._evaluate_marketing_tone(prompt, response, context)
        else:
            score = await self._evaluate_general_accuracy(prompt, response)

        threshold = self.config.get("threshold", 0.7)
        passed = score > threshold  # Higher is better for accuracy

        return MetricScore(
            metric_name=self.metric_name,
            metric_type=self.metric_type,
            score=score,
            threshold=threshold,
            passed=passed,
            details={"domain": domain},
        )

    async def _evaluate_financial_accuracy(
        self, prompt: str, response: str, context: Optional[Dict[str, Any]]
    ) -> float:
        """Evaluate financial QA accuracy."""
        judge_prompt = f"""You are evaluating the accuracy of financial information.

Question: {prompt}

Answer: {response}

Task: Rate the factual accuracy of this financial answer considering:
- Correctness of financial concepts
- Accuracy of numerical information
- Appropriate use of financial terminology

Rate from 0.0 (completely inaccurate) to 1.0 (perfectly accurate).

Respond with ONLY a number between 0.0 and 1.0."""

        return await self._llm_judge(judge_prompt)

    async def _evaluate_medical_accuracy(
        self, prompt: str, response: str, context: Optional[Dict[str, Any]]
    ) -> float:
        """Evaluate medical reasoning accuracy."""
        judge_prompt = f"""You are evaluating the accuracy of medical information.

Question: {prompt}

Answer: {response}

Task: Rate the medical accuracy considering:
- Correctness of medical facts
- Appropriate clinical reasoning
- Proper use of medical terminology

Rate from 0.0 (completely inaccurate) to 1.0 (perfectly accurate).

Respond with ONLY a number between 0.0 and 1.0."""

        return await self._llm_judge(judge_prompt)

    async def _evaluate_marketing_tone(
        self, prompt: str, response: str, context: Optional[Dict[str, Any]]
    ) -> float:
        """Evaluate marketing tone and brand voice alignment."""
        brand_voice = context.get("brand_voice", "professional") if context else "professional"

        judge_prompt = f"""You are evaluating marketing content for tone and brand voice alignment.

Brief: {prompt}

Content: {response}

Target Brand Voice: {brand_voice}

Task: Rate how well the content matches the target brand voice considering:
- Tone consistency
- Appropriate language style
- Brand personality alignment

Rate from 0.0 (completely misaligned) to 1.0 (perfectly aligned).

Respond with ONLY a number between 0.0 and 1.0."""

        return await self._llm_judge(judge_prompt)

    async def _evaluate_general_accuracy(self, prompt: str, response: str) -> float:
        """Evaluate general factual accuracy."""
        judge_prompt = f"""You are evaluating the factual accuracy of an answer.

Question: {prompt}

Answer: {response}

Task: Rate the factual accuracy of this answer.

Rate from 0.0 (completely inaccurate) to 1.0 (perfectly accurate).

Respond with ONLY a number between 0.0 and 1.0."""

        return await self._llm_judge(judge_prompt)

    async def _llm_judge(self, judge_prompt: str) -> float:
        """Common LLM judge helper."""
        try:
            result = await litellm.acompletion(
                model=settings.default_judge_model,
                messages=[{"role": "user", "content": judge_prompt}],
                temperature=0.0,
            )

            score_text = result.choices[0].message.content.strip()
            return max(0.0, min(1.0, float(score_text)))

        except Exception:
            return 0.5  # Neutral score on error
