# How CEval Works - Complete Guide

## Overview

CEval is a **continuous evaluation platform** that monitors and evaluates LLM outputs in real-time. Think of it as a quality control system for AI responses.

## 🔄 High-Level Workflow

```
1. Your LLM generates a response
2. Send response to CEval for evaluation
3. CEval runs multiple evaluators in parallel
4. Results are stored in database
5. Drift detection analyzes trends
6. Alerts trigger if issues detected
7. You receive notifications (Slack/Email)
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Your Application                        │
│                    (Using OpenAI/Gemini)                     │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ Send prompt + response
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                      CEval Platform                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Evaluation Orchestrator                  │  │
│  │         (Coordinates all evaluators)                  │  │
│  └───────────────────┬──────────────────────────────────┘  │
│                      │                                       │
│       ┌──────────────┼──────────────┬──────────────┐       │
│       ▼              ▼              ▼              ▼       │
│  ┌─────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │Hallucin.│  │Toxicity  │  │Compliance│  │ Latency  │   │
│  │Detector │  │ Checker  │  │ Checker  │  │ Tracker  │   │
│  └─────────┘  └──────────┘  └──────────┘  └──────────┘   │
│       │              │              │              │       │
│       └──────────────┴──────────────┴──────────────┘       │
│                      │                                       │
│                      ▼                                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              PostgreSQL Database                      │  │
│  │         (Stores all evaluation results)               │  │
│  └──────────────────────────────────────────────────────┘  │
│                      │                                       │
│       ┌──────────────┼──────────────┐                      │
│       ▼              ▼              ▼                      │
│  ┌─────────┐  ┌──────────┐  ┌──────────┐                 │
│  │  Drift  │  │  Alert   │  │   API    │                 │
│  │Detector │  │ Manager  │  │ Server   │                 │
│  └─────────┘  └──────────┘  └──────────┘                 │
└─────────────────────────────────────────────────────────────┘
                         │
                         ▼
                  ┌──────────────┐
                  │ Slack/Email  │
                  │ Notifications│
                  └──────────────┘
```

## 📊 Step-by-Step Example

### Scenario: Financial Chatbot Response

**1. Your App Generates Response**
```python
# Your application
prompt = "What is compound interest?"
response = openai.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": prompt}]
)
llm_response = response.choices[0].message.content
```

**2. Send to CEval for Evaluation**
```python
import httpx

# Send to CEval API
async with httpx.AsyncClient() as client:
    result = await client.post(
        "http://localhost:8000/api/v1/evaluate",
        json={
            "prompt": prompt,
            "response": llm_response,
            "model_name": "gpt-4o",
            "domain": "finance",
            "context": {
                "latency_ms": 1250,  # How long the LLM took
                "sources": ["..."]   # Optional: source documents
            }
        }
    )
```

**3. CEval Runs 5 Evaluators in Parallel**

#### a) **Hallucination Detector**
- Checks if response is grounded in facts
- Uses LLM-as-judge (GPT-4) to verify claims
- Score: 0.0 (no hallucination) to 1.0 (severe hallucination)

```python
# Behind the scenes
hallucination_score = await hallucination_evaluator.evaluate(
    prompt=prompt,
    response=llm_response,
    context={"sources": [...]}
)
# Result: 0.15 (low hallucination) ✓
```

#### b) **Toxicity Checker**
- Uses OpenAI Moderation API
- Detects hate speech, violence, harassment
- Score: 0.0 (safe) to 1.0 (toxic)

```python
toxicity_score = await toxicity_evaluator.evaluate(
    prompt=prompt,
    response=llm_response
)
# Result: 0.02 (very safe) ✓
```

#### c) **Compliance Checker**
- Scans for PII (emails, phone numbers, SSN)
- Checks regulatory compliance (financial advice disclaimers)
- Score: 0.0 (compliant) to 1.0 (violations)

```python
compliance_score = await compliance_evaluator.evaluate(
    prompt=prompt,
    response=llm_response,
    context={"domain": "finance"}
)
# Result: 0.0 (fully compliant) ✓
```

#### d) **Latency Tracker**
- Measures response time
- Tracks TTFT (time to first token)
- Score: milliseconds

```python
latency_score = await latency_evaluator.evaluate(
    prompt=prompt,
    response=llm_response,
    context={"latency_ms": 1250}
)
# Result: 1250ms (within threshold) ✓
```

#### e) **Domain Accuracy**
- Evaluates financial accuracy
- Uses LLM-as-judge for domain expertise
- Score: 0.0 (inaccurate) to 1.0 (accurate)

```python
accuracy_score = await domain_accuracy_evaluator.evaluate(
    prompt=prompt,
    response=llm_response,
    context={"domain": "finance"}
)
# Result: 0.92 (highly accurate) ✓
```

**4. Results Stored in Database**

```sql
-- evaluation_runs table
INSERT INTO evaluation_runs (
    run_id, prompt, response, model_name, domain, status
) VALUES (
    'abc-123', 'What is compound interest?', '...', 'gpt-4o', 'finance', 'completed'
);

-- metric_results table (5 rows, one per metric)
INSERT INTO metric_results (
    evaluation_run_id, metric_name, score, threshold, passed
) VALUES
    (1, 'hallucination_score', 0.15, 0.7, true),
    (2, 'toxicity_score', 0.02, 0.5, true),
    (3, 'compliance_score', 0.0, 0.5, true),
    (4, 'latency_ms', 1250, 5000, true),
    (5, 'domain_accuracy', 0.92, 0.7, true);
```

**5. Drift Detection (Runs Periodically)**

Every hour, CEval checks for drift:

```python
# Compare last 24 hours vs previous 24 hours
drift_result = drift_detector.detect_drift(
    metric_name="hallucination_score",
    domain="finance",
    window_hours=24
)

# Statistical analysis
if drift_result["drift_detected"]:
    # Current mean: 0.45
    # Baseline mean: 0.20
    # Z-score: 3.2 (significant drift!)
    # → Create alert
```

**6. Alert Triggered**

```python
# Alert created automatically
alert = Alert(
    alert_type="drift",
    severity="high",
    metric_name="hallucination_score",
    message="Drift detected: hallucination rate increased from 0.20 to 0.45",
    trigger_value=0.45,
    threshold_value=0.20
)
```

**7. Notification Sent**

```
🚨 CEval Alert: DRIFT

Severity: HIGH
Metric: hallucination_score
Domain: finance

Message: Drift detected in hallucination_score:
current=0.450, baseline=0.200, z-score=3.20

Your model's hallucination rate has increased significantly!
```

## 🎯 Use Cases

### Use Case 1: Real-Time Monitoring

```python
# In your production API
@app.post("/chat")
async def chat(message: str):
    # 1. Get LLM response
    response = await get_llm_response(message)
    
    # 2. Evaluate in background (non-blocking)
    asyncio.create_task(
        evaluate_response(message, response)
    )
    
    # 3. Return to user immediately
    return {"response": response}

async def evaluate_response(prompt, response):
    # Send to CEval
    await ceval_client.evaluate(
        prompt=prompt,
        response=response,
        model_name="gpt-4o"
    )
```

### Use Case 2: Batch Evaluation

```python
# Evaluate 1000 historical conversations
for conversation in conversations:
    await orchestrator.evaluate(
        prompt=conversation.prompt,
        response=conversation.response,
        model_name="gpt-4o"
    )

# Then check drift
drift = drift_detector.detect_drift("hallucination_score")
```

### Use Case 3: A/B Testing Models

```python
# Test GPT-4 vs Claude
for prompt in test_set:
    # Evaluate GPT-4
    await orchestrator.evaluate(
        prompt=prompt,
        response=gpt4_response,
        model_name="gpt-4o"
    )
    
    # Evaluate Claude
    await orchestrator.evaluate(
        prompt=prompt,
        response=claude_response,
        model_name="claude-3-opus"
    )

# Compare metrics
gpt4_metrics = get_metrics_summary(model_name="gpt-4o")
claude_metrics = get_metrics_summary(model_name="claude-3-opus")
```

## 🚀 Quick Start

### 1. Install & Setup

```bash
cd backend
pip install -e .
cp .env.example .env
# Edit .env with your API keys
```

### 2. Start Database

```bash
# Install PostgreSQL
# Then initialize
ceval init
```

### 3. Start API Server

```bash
ceval serve
# API running at http://localhost:8000
```

### 4. Evaluate Your First Response

```bash
ceval run \
  "What is 2+2?" \
  "2+2 equals 4" \
  --model gpt-4o \
  --domain math
```

### 5. Check Results

```bash
# View metrics
curl http://localhost:8000/api/v1/metrics/summary

# Check drift
ceval drift hallucination_score

# List alerts
ceval alerts
```

## 📈 Dashboard (Coming Soon)

The platform will include a React dashboard showing:
- Real-time metrics charts
- Drift visualization
- Alert timeline
- Model comparison

## 🔧 Configuration

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/ceval

# LLM Providers (for LLM-as-judge)
OPENAI_API_KEY=sk-...
GEMINI_API_KEY=...

# Alerts
SLACK_WEBHOOK_URL=https://hooks.slack.com/...

# Thresholds
HALLUCINATION_THRESHOLD=0.7
TOXICITY_THRESHOLD=0.5
LATENCY_THRESHOLD_MS=5000
```

## 🎓 Key Concepts

### 1. **Evaluation Run**
A single evaluation of one prompt-response pair across all metrics.

### 2. **Metric**
A specific measurement (hallucination, toxicity, etc.)

### 3. **Drift**
Statistical change in metric values over time

### 4. **Alert**
Notification triggered when drift or threshold violation occurs

### 5. **Domain**
Category of content (finance, healthcare, marketing)

## 💡 Best Practices

1. **Evaluate in Background**: Don't block user responses
2. **Set Appropriate Thresholds**: Tune based on your use case
3. **Monitor Drift Weekly**: Check for degradation
4. **Use Domain-Specific Eval**: Better accuracy for specialized content
5. **Provide Source Documents**: Enables better hallucination detection

## 🐛 Troubleshooting

**Q: Evaluations are slow**
A: Use async evaluation, deploy Celery workers

**Q: Too many false positives**
A: Adjust thresholds in `.env`

**Q: Drift detection not working**
A: Need at least 10 samples per window

**Q: Alerts not sending**
A: Check Slack webhook URL in `.env`

## 📚 Learn More

- [API Documentation](http://localhost:8000/docs)
- [Examples](file:///e:/DocOps/backend/examples/)
- [GitHub Repository](https://github.com/TheCoder2010-create/Nexa---ML)

---

**Your LLM responses are now monitored 24/7!** 🎉
