"""Configuration management for CEval."""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Database
    database_url: str = "postgresql://user:password@localhost:5432/ceval"
    timescale_enabled: bool = True

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # LLM Provider API Keys
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None

    # Default LLM Configuration
    default_eval_model: str = "gpt-4o"
    default_judge_model: str = "gpt-4o"

    # Toxicity Detection
    perspective_api_key: Optional[str] = None

    # Alert Configuration
    slack_webhook_url: Optional[str] = None
    alert_email_from: Optional[str] = None
    alert_email_to: Optional[str] = None

    # Application Settings
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    log_level: str = "INFO"
    environment: str = "development"

    # Drift Detection Thresholds
    drift_z_score_threshold: float = 2.5
    drift_window_size: int = 100

    # Alert Thresholds
    hallucination_threshold: float = 0.7
    toxicity_threshold: float = 0.5
    latency_threshold_ms: int = 5000


# Global settings instance
settings = Settings()
