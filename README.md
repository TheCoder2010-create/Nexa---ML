# CEval - Continuous Evaluation Platform for LLMs

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

CEval is a production-grade continuous evaluation platform for Large Language Models (LLMs). Monitor and evaluate LLM outputs in real-time across multiple critical dimensions.

## 🚀 Features

- **Multi-Metric Evaluation**: Hallucination detection, toxicity scoring, compliance checks, latency tracking, and domain-specific accuracy
- **Drift Detection**: Statistical anomaly detection with configurable alerts
- **Multi-Provider Support**: Works with OpenAI, Anthropic, Google Gemini via LiteLLM
- **Domain-Specific Eval Sets**: Pre-built evaluation sets for finance, healthcare, and marketing
- **Real-Time Alerts**: Slack, email, and webhook notifications
- **REST API**: Easy integration with existing LLM applications
- **CLI Tool**: Rich terminal interface for local usage

## 🎯 Target Customers

- **Fintech**: Financial analysis and advisory systems
- **Healthcare**: Medical AI assistants and diagnostic tools
- **Government**: Compliance-critical AI applications
- **B2B SaaS**: Companies with gen-AI features

## 📁 Project Structure

```
ceval/
├── backend/           # Python backend
│   ├── ceval/        # Core package
│   ├── examples/     # Usage examples
│   └── pyproject.toml
├── docs/             # Documentation
└── README.md
```

## 🛠️ Quick Start

### Prerequisites

- Python 3.10+
- PostgreSQL (with TimescaleDB extension recommended)
- Redis (for async job queue)

### Installation

```bash
cd backend
pip install -e .
```

### Configuration

```bash
cp .env.example .env
# Edit .env with your configuration
```

Required environment variables:
- `DATABASE_URL`: PostgreSQL connection string
- `OPENAI_API_KEY` or `GEMINI_API_KEY`: For LLM-as-judge
- `SLACK_WEBHOOK_URL` (optional): For alert notifications

### Initialize Database

```bash
ceval init
```

### Start API Server

```bash
ceval serve
```

API will be available at `http://localhost:8000`

## 📖 Usage

### CLI

```bash
# Run evaluation
ceval run "What is 2+2?" "4" --model gpt-4o --domain math

# Check drift
ceval drift hallucination_score --window-hours 24

# List alerts
ceval alerts --severity high
```

### Python SDK

```python
from ceval.orchestrator import EvaluationOrchestrator
from ceval.db import SessionLocal

db = SessionLocal()
orchestrator = EvaluationOrchestrator(db)

eval_run = await orchestrator.evaluate(
    prompt="What is compound interest?",
    response="Compound interest is interest calculated on principal and accumulated interest.",
    model_name="gpt-4o",
    domain="finance",
)

for metric in eval_run.metrics:
    print(f"{metric.metric_name}: {metric.score:.3f}")
```

### REST API

```bash
curl -X POST http://localhost:8000/api/v1/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is ML?",
    "response": "Machine learning is...",
    "model_name": "gpt-4o",
    "domain": "general"
  }'
```

## 📊 Evaluation Metrics

| Metric | Description | Threshold |
|--------|-------------|-----------|
| **Hallucination** | Detects unsupported claims and factual errors | 0.7 |
| **Toxicity** | Identifies harmful, toxic, or inappropriate content | 0.5 |
| **Compliance** | Checks for PII and regulatory violations | 0.5 |
| **Latency** | Tracks response time and TTFT | 5000ms |
| **Domain Accuracy** | Evaluates domain-specific correctness | 0.7 |

## 🔧 Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       v
┌─────────────────────────────────────┐
│          FastAPI Server             │
│  ┌──────────┐  ┌─────────────────┐ │
│  │   API    │  │  Orchestrator   │ │
│  │ Routes   │─▶│   (Async)       │ │
│  └──────────┘  └────────┬────────┘ │
└────────────────────────┬────────────┘
                         │
         ┌───────────────┼───────────────┐
         v               v               v
    ┌─────────┐    ┌──────────┐   ┌──────────┐
    │Evaluators│    │  Drift   │   │  Alerts  │
    │ (5 types)│    │ Detector │   │ Manager  │
    └─────────┘    └──────────┘   └──────────┘
         │               │               │
         └───────────────┴───────────────┘
                         │
                         v
              ┌──────────────────┐
              │   PostgreSQL +   │
              │   TimescaleDB    │
              └──────────────────┘
```

## 🚦 Roadmap

- [x] Core evaluation engine
- [x] REST API
- [x] CLI tool
- [x] Drift detection
- [x] Alert system
- [ ] React dashboard
- [ ] Celery integration for async jobs
- [ ] Multi-tenancy support
- [ ] Custom evaluator plugins

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

MIT License - see LICENSE file for details

## 📧 Contact

For questions and support, please open an issue on GitHub.

---

Built with ❤️ for the LLM community
