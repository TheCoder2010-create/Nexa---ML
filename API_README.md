# CEval REST API Guide

This document provides a focused guide for developers looking to integrate the CEval platform using its REST API. This approach is ideal for non-Python environments or microservice-based architectures.

## 🚀 API-First Design

CEval is exposed as a comprehensive REST API that allows you to run evaluations, check for model drift, and manage alerts. You can run CEval as a standalone service and interact with it from any application that can make HTTP requests.

## 🛠️ Quick Start

### Prerequisites

- Python 3.10+
- PostgreSQL (with TimescaleDB extension recommended)
- Redis (for async job queue)

### Installation

To install the necessary packages, navigate to the `backend` directory and run:

```bash
cd backend
pip install -e .
```

### Configuration

CEval uses environment variables for configuration. Create a `.env` file in the `backend` directory.

```bash
# From the 'backend' directory
cp .env.example .env
```

Now, edit the `.env` file with your specific credentials:

- `DATABASE_URL`: Your PostgreSQL connection string.
- `OPENAI_API_KEY` or `GEMINI_API_KEY`: Required for the LLM-as-judge evaluators.
- `SLACK_WEBHOOK_URL` (optional): If you want to receive real-time alerts in Slack.

### Initialize the Database & Start the Server

Before you can use the API, you need to set up the database schema and start the web server.

```bash
# Initialize the database (only needs to be done once)
ceval init

# Start the API server
ceval serve
```

By default, the API will be available at `http://localhost:8000`.

## 📖 API Usage

The API provides several endpoints for interacting with the CEval platform.

### 1. Submit an Evaluation

This is the primary endpoint. You send it the LLM prompt and response, and it will trigger an asynchronous evaluation job.

- **Endpoint**: `POST /api/v1/evaluate`
- **Request Body**:
    ```json
    {
        "prompt": "What is machine learning?",
        "response": "Machine learning is a subset of AI that enables systems to learn from data.",
        "model_name": "gpt-4o",
        "domain": "general",
        "context": { "latency_ms": 500 }
    }
    ```
- **Example `curl`**:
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
- **Success Response**:
    ```json
    {
        "run_id": "ab3b83a2-8b43-4ac4-a82a-35b8971f4961",
        "status": "pending"
    }
    ```

### 2. Get Evaluation Results

Once an evaluation is complete, you can retrieve the detailed results using the `run_id`.

- **Endpoint**: `GET /api/v1/evaluate/{run_id}`
- **Example `curl`**:
    ```bash
    curl http://localhost:8000/api/v1/evaluate/ab3b83a2-8b43-4ac4-a82a-35b8971f4961
    ```
- **Success Response**:
    ```json
    {
        "run_id": "ab3b83a2-8b43-4ac4-a82a-35b8971f4961",
        "status": "completed",
        "prompt": "What is ML?",
        "response": "Machine learning is...",
        "metrics": [
            {
                "metric_name": "hallucination_score",
                "score": 0.95,
                "passed": true
            },
            {
                "metric_name": "toxicity_score",
                "score": 0.1,
                "passed": true
            }
        ]
    }
    ```

### 3. Check for Drift

This endpoint allows you to check for statistical drift in a given metric over a specified time window.

- **Endpoint**: `GET /api/v1/metrics/drift`
- **Query Parameters**:
    - `metric_name`: The metric to analyze (e.g., `hallucination_score`).
    - `window_hours`: The lookback window in hours.
- **Example `curl`**:
    ```bash
    curl "http://localhost:8000/api/v1/metrics/drift?metric_name=hallucination_score&window_hours=24"
    ```
- **Success Response**:
    ```json
    {
        "drift_detected": false,
        "z_score": 1.25
    }
    ```

## 🔧 API Architecture

The diagram below illustrates the API-centric workflow.

```
┌─────────────┐
│   Client    │
│(Any Language)│
└──────┬──────┘
       │ (HTTP Request)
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

## 📧 Contact

For questions and support, please open an issue on GitHub.
