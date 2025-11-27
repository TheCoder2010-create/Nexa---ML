# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-11-27

### Added
- Initial release of CEval platform
- Core evaluation engine with 5 evaluators:
  - Hallucination detection
  - Toxicity scoring
  - Compliance checking
  - Latency tracking
  - Domain-specific accuracy
- Drift detection with statistical analysis
- Alert management with Slack integration
- REST API with FastAPI
- CLI tool with Typer
- PostgreSQL/TimescaleDB support
- Multi-provider LLM support via LiteLLM
- Example usage scripts

### Features
- Async evaluation orchestration
- Configurable thresholds
- Domain-specific eval sets (finance, healthcare, marketing)
- Z-score and KL divergence drift detection
- Rich terminal UI

[0.1.0]: https://github.com/yourusername/ceval/releases/tag/v0.1.0
