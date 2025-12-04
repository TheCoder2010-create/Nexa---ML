# CEval Python SDK Guide

This document provides a focused guide for developers looking to integrate the CEval platform into their Python applications using the SDK-first approach.

## 🚀 SDK-First Philosophy

CEval is built with an SDK-first philosophy. The core logic is designed to be imported and used directly by your Python application, providing a simple and powerful way to integrate continuous evaluation into your existing workflows. While a REST API is also available, the primary design focus is on this direct SDK integration.

## 🛠️ Quick Start

### Prerequisites

- Python 3.10+
- PostgreSQL (with TimescaleDB extension recommended)
- Redis (for async job queue)

### Installation

To install the necessary packages, navigate to the `backend` directory and run:

```
bash
cd backend
pip install -e .
```
This installs the project in an "editable" mode, which is great for development.

### Configuration

CEval uses environment variables for configuration. Create a `.env` file in the `backend` directory.
```
bash
# From the 'backend' directory
cp .env.example .env
```
Now, edit the `.env` file with your specific credentials:

- `DATABASE_URL`: Your PostgreSQL connection string.
- `OPENAI_API_KEY` or `GEMINI_API_KEY`: Required for the LLM-as-judge evaluators.
- `SLACK_WEBHOOK_URL` (optional): If you want to receive real-time alerts in Slack.

### Initialize the Database

Before you can record evaluations, you need to set up the database schema.

```
bash
ceval init
```
## 📖 SDK Usage

The primary entry point for the SDK is the `EvaluationOrchestrator`. You instantiate it with a database session and then call the `evaluate` method.

### Example

Here is a simple example of how to run an evaluation within your Python code:

```
python
import asyncio
from ceval.orchestrator import EvaluationOrchestrator
from ceval.db import SessionLocal, init_db

async def main():
    # Initialize the database (only needs to be done once)
    init_db()

    # Create a database session
    db = SessionLocal()

    try:
        # Instantiate the orchestrator
        orchestrator = EvaluationOrchestrator(db)

        # Run an evaluation
        eval_run = await orchestrator.evaluate(
            prompt="What is compound interest?",
            response="Compound interest is interest calculated on principal and accumulated interest.",
            model_name="gpt-4o",
            domain="finance",
        )

        # Print the results
        print(f"Evaluation ID: {eval_run.run_id}")
        print("\nMetrics:")
        for metric in eval_run.metrics:
            print(f"  - {metric.metric_name}: {metric.score:.3f} (passed: {metric.passed})")

    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(main())

```
## 🔧 Architecture

The diagram below illustrates how your application interacts with the CEval SDK.

```
┌─────────────────────────────┐
│      Your Application       │
│    (e.g., my_llm_app.py)    │
│                             │
│  from ceval.orchestrator    │
│    import EvaluationOrchestrator │
│                             │
│  orchestrator.evaluate(...) │
└──────────────┬──────────────┘
               │ (Integrates via SDK)
               v
┌─────────────────────────────┐
│          CEval SDK          │
│ ┌─────────────────────────┐ │
│ │ EvaluationOrchestrator  │ │
│ └────────────┬────────────┘ │
│              │ (Uses)       │
│     ┌────────┼──────────┐   │
│     v        v          v   │
│┌─────────┐┌─────────┐┌────────┐
││Hallucin-││Toxicity ││... more│
││ation    ││Evaluator││Evalua- │
││Evaluator│└─────────┘│tors... │
│└──────
└─────────────────────────────┘
               │ (Stores Results)
               v
┌─────────────────────────────┐
│          Database           │
│ (PostgreSQL w/ TimescaleDB) │
└─────────────────────────────┘
```
The `EvaluationOrchestrator` is the central component. It takes your LLM's prompt and response, runs them through a series of specialized evaluators (like Hallucination, Toxicity, etc.), and records the results in the database for tracking, alerting, and drift detection.

## Extending CEval with Custom Evaluators

CEval is designed to be extensible. You can define new evaluators to expand its capabilities beyond the built-in ones. To do this, your custom evaluator class should inherit from `ceval.evaluators.base.BaseEvaluator` and implement the asynchronous `evaluate` method. This method will contain the logic for your specific evaluation.

Here's a conceptual example of a custom evaluator:

```
python
from ceval.evaluators.base import BaseEvaluator
from sqlalchemy.orm import Session

class MyCustomEvaluator(BaseEvaluator):
    name = "MyCustomMetric"
    description = "Checks for a specific custom condition."
    threshold = 0.5 # Example threshold

    async def evaluate(
        self,
        prompt: str,
        response: str,
        session: Session, # Provided for database access if needed
        **kwargs
    ) -> float:
        # Implement your custom evaluation logic here.
        # This example just returns a dummy score.
        score = 0.75 if "keyword" in response.lower() else 0.25
        return score

```
Once implemented, the `EvaluationOrchestrator` will automatically discover and use these new evaluators if they are placed in the `ceval/evaluators` directory and properly configured (e.g., registered with the orchestrator).

## 📧 Contact

For questions and support, please open an issue on GitHub.