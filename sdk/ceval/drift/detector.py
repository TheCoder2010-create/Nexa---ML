"""Drift detection module."""

from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func
import numpy as np
from scipy import stats

from ceval.db.models import MetricResult, DriftSnapshot, Alert
from ceval.config import settings
import uuid


class DriftDetector:
    """Detects drift in evaluation metrics over time."""

    def __init__(self, db: Session):
        """Initialize drift detector."""
        self.db = db

    def detect_drift(
        self,
        metric_name: str,
        domain: Optional[str] = None,
        model_name: Optional[str] = None,
        window_hours: int = 24,
    ) -> Dict[str, Any]:
        """
        Detect drift for a specific metric.

        Args:
            metric_name: Name of the metric to check
            domain: Optional domain filter
            model_name: Optional model filter
            window_hours: Time window for comparison (default: 24 hours)

        Returns:
            Dict with drift analysis results
        """
        # Get current window (last N hours)
        current_end = datetime.utcnow()
        current_start = current_end - timedelta(hours=window_hours)

        # Get baseline window (previous N hours)
        baseline_end = current_start
        baseline_start = baseline_end - timedelta(hours=window_hours)

        # Fetch metrics for both windows
        current_scores = self._get_metric_scores(
            metric_name, current_start, current_end, domain, model_name
        )
        baseline_scores = self._get_metric_scores(
            metric_name, baseline_start, baseline_end, domain, model_name
        )

        if len(current_scores) < 10 or len(baseline_scores) < 10:
            return {
                "drift_detected": False,
                "reason": "Insufficient data",
                "current_sample_size": len(current_scores),
                "baseline_sample_size": len(baseline_scores),
            }

        # Calculate statistics
        current_mean = np.mean(current_scores)
        current_std = np.std(current_scores)
        baseline_mean = np.mean(baseline_scores)
        baseline_std = np.std(baseline_scores)

        # Z-score test
        z_score = abs(current_mean - baseline_mean) / (
            baseline_std / np.sqrt(len(baseline_scores))
        )

        # KL divergence (distribution shift)
        kl_div = self._calculate_kl_divergence(baseline_scores, current_scores)

        # Determine if drift detected
        drift_detected = z_score > settings.drift_z_score_threshold

        result = {
            "drift_detected": drift_detected,
            "z_score": float(z_score),
            "kl_divergence": float(kl_div),
            "current_mean": float(current_mean),
            "current_std": float(current_std),
            "baseline_mean": float(baseline_mean),
            "baseline_std": float(baseline_std),
            "current_sample_size": len(current_scores),
            "baseline_sample_size": len(baseline_scores),
        }

        # Create drift snapshot
        self._create_snapshot(
            metric_name,
            domain,
            model_name,
            current_scores,
            current_start,
            current_end,
            drift_detected,
            z_score,
        )

        # Create alert if drift detected
        if drift_detected:
            self._create_drift_alert(metric_name, domain, model_name, result)

        return result

    def _get_metric_scores(
        self,
        metric_name: str,
        start_time: datetime,
        end_time: datetime,
        domain: Optional[str],
        model_name: Optional[str],
    ) -> List[float]:
        """Fetch metric scores for a time window."""
        from ceval.db.models import EvaluationRun

        query = (
            self.db.query(MetricResult.score)
            .join(EvaluationRun)
            .filter(MetricResult.metric_name == metric_name)
            .filter(MetricResult.created_at >= start_time)
            .filter(MetricResult.created_at < end_time)
        )

        if domain:
            query = query.filter(EvaluationRun.domain == domain)

        if model_name:
            query = query.filter(EvaluationRun.model_name == model_name)

        results = query.all()
        return [r[0] for r in results]

    def _calculate_kl_divergence(
        self, baseline: List[float], current: List[float]
    ) -> float:
        """Calculate KL divergence between two distributions."""
        # Create histograms
        bins = np.linspace(
            min(min(baseline), min(current)),
            max(max(baseline), max(current)),
            20,
        )

        baseline_hist, _ = np.histogram(baseline, bins=bins, density=True)
        current_hist, _ = np.histogram(current, bins=bins, density=True)

        # Add small epsilon to avoid log(0)
        epsilon = 1e-10
        baseline_hist = baseline_hist + epsilon
        current_hist = current_hist + epsilon

        # Normalize
        baseline_hist = baseline_hist / baseline_hist.sum()
        current_hist = current_hist / current_hist.sum()

        # Calculate KL divergence
        kl_div = np.sum(current_hist * np.log(current_hist / baseline_hist))

        return kl_div

    def _create_snapshot(
        self,
        metric_name: str,
        domain: Optional[str],
        model_name: Optional[str],
        scores: List[float],
        window_start: datetime,
        window_end: datetime,
        drift_detected: bool,
        drift_score: float,
    ) -> None:
        """Create a drift snapshot."""
        snapshot = DriftSnapshot(
            metric_name=metric_name,
            domain=domain,
            model_name=model_name,
            mean=float(np.mean(scores)),
            std_dev=float(np.std(scores)),
            median=float(np.median(scores)),
            p95=float(np.percentile(scores, 95)),
            p99=float(np.percentile(scores, 99)),
            sample_size=len(scores),
            window_start=window_start,
            window_end=window_end,
            drift_detected=drift_detected,
            drift_score=float(drift_score),
        )
        self.db.add(snapshot)
        self.db.commit()

    def _create_drift_alert(
        self,
        metric_name: str,
        domain: Optional[str],
        model_name: Optional[str],
        drift_result: Dict[str, Any],
    ) -> None:
        """Create an alert for detected drift."""
        alert = Alert(
            alert_id=str(uuid.uuid4()),
            alert_type="drift",
            severity="high",
            metric_name=metric_name,
            trigger_value=drift_result["current_mean"],
            threshold_value=drift_result["baseline_mean"],
            domain=domain,
            model_name=model_name,
            message=f"Drift detected in {metric_name}: current={drift_result['current_mean']:.3f}, baseline={drift_result['baseline_mean']:.3f}, z-score={drift_result['z_score']:.2f}",
            details=drift_result,
            status="active",
        )
        self.db.add(alert)
        self.db.commit()
