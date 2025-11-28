"""Database models for CEval."""

from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from ceval.db.database import Base


class EvaluationRun(Base):
    """Stores metadata for each evaluation run."""

    __tablename__ = "evaluation_runs"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(String(64), unique=True, index=True, nullable=False)
    
    # Input data
    prompt = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    context = Column(JSON, nullable=True)  # Optional context/source documents
    
    # Model information
    model_name = Column(String(128), nullable=False)
    provider = Column(String(64), nullable=True)
    
    # Domain classification
    domain = Column(String(64), nullable=True, index=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Status
    status = Column(String(32), default="pending")  # pending, running, completed, failed
    error_message = Column(Text, nullable=True)
    
    # Relationships
    metrics = relationship("MetricResult", back_populates="evaluation_run", cascade="all, delete-orphan")


class MetricResult(Base):
    """Stores individual metric scores for each evaluation."""

    __tablename__ = "metric_results"

    id = Column(Integer, primary_key=True, index=True)
    evaluation_run_id = Column(Integer, ForeignKey("evaluation_runs.id"), nullable=False, index=True)
    
    # Metric information
    metric_name = Column(String(64), nullable=False, index=True)
    metric_type = Column(String(64), nullable=False)  # hallucination, toxicity, latency, etc.
    
    # Score
    score = Column(Float, nullable=False)
    threshold = Column(Float, nullable=True)
    passed = Column(Boolean, nullable=True)
    
    # Additional metadata
    details = Column(JSON, nullable=True)
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    evaluation_run = relationship("EvaluationRun", back_populates="metrics")


class Alert(Base):
    """Stores triggered alerts for degradation events."""

    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(String(64), unique=True, index=True, nullable=False)
    
    # Alert information
    alert_type = Column(String(64), nullable=False, index=True)  # drift, threshold, anomaly
    severity = Column(String(32), nullable=False)  # low, medium, high, critical
    
    # Trigger information
    metric_name = Column(String(64), nullable=False)
    trigger_value = Column(Float, nullable=False)
    threshold_value = Column(Float, nullable=True)
    
    # Context
    domain = Column(String(64), nullable=True, index=True)
    model_name = Column(String(128), nullable=True)
    message = Column(Text, nullable=False)
    details = Column(JSON, nullable=True)
    
    # Status
    status = Column(String(32), default="active")  # active, acknowledged, resolved
    acknowledged_at = Column(DateTime(timezone=True), nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Notification tracking
    notified = Column(Boolean, default=False)
    notification_channels = Column(JSON, nullable=True)


class DriftSnapshot(Base):
    """Stores drift detection snapshots for time-series analysis."""

    __tablename__ = "drift_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    
    # Metric information
    metric_name = Column(String(64), nullable=False, index=True)
    domain = Column(String(64), nullable=True, index=True)
    model_name = Column(String(128), nullable=True, index=True)
    
    # Statistical measures
    mean = Column(Float, nullable=False)
    std_dev = Column(Float, nullable=False)
    median = Column(Float, nullable=False)
    p95 = Column(Float, nullable=True)
    p99 = Column(Float, nullable=True)
    
    # Sample information
    sample_size = Column(Integer, nullable=False)
    window_start = Column(DateTime(timezone=True), nullable=False)
    window_end = Column(DateTime(timezone=True), nullable=False)
    
    # Drift detection
    drift_detected = Column(Boolean, default=False)
    drift_score = Column(Float, nullable=True)
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
