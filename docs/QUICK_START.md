# Quick Start Guide

## 5-Minute Setup

### Step 1: Install Dependencies

```bash
cd e:/DocOps/backend
pip install -e .
```

### Step 2: Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and add your API key:
```bash
OPENAI_API_KEY=sk-your-key-here
# OR
GEMINI_API_KEY=your-gemini-key
```

### Step 3: Initialize Database

```bash
# Install PostgreSQL first, then:
ceval init
```

### Step 4: Start the Server

```bash
ceval serve
```

Server runs at: http://localhost:8000

### Step 5: Test It!

**Option A: CLI**
```bash
ceval run "What is AI?" "AI is artificial intelligence" --model gpt-4o
```

**Option B: API**
```bash
curl -X POST http://localhost:8000/api/v1/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is AI?",
    "response": "AI is artificial intelligence",
    "model_name": "gpt-4o"
  }'
```

**Option C: Python**
```python
from ceval.orchestrator import EvaluationOrchestrator
from ceval.db import SessionLocal

db = SessionLocal()
orchestrator = EvaluationOrchestrator(db)

result = await orchestrator.evaluate(
    prompt="What is AI?",
    response="AI is artificial intelligence",
    model_name="gpt-4o"
)

for metric in result.metrics:
    print(f"{metric.metric_name}: {metric.score}")
```

## What You Get

✅ **5 Metrics** evaluated automatically:
- Hallucination detection
- Toxicity scoring
- Compliance checking
- Latency tracking
- Domain accuracy

✅ **Drift Detection** - Monitors changes over time

✅ **Alerts** - Get notified via Slack when issues arise

## Next Steps

1. Read [How It Works](HOW_IT_WORKS.md)
2. Check [Examples](file:///e:/DocOps/backend/examples/)
3. Set up Slack alerts
4. Deploy to production

## Need Help?

- API Docs: http://localhost:8000/docs
- GitHub: https://github.com/TheCoder2010-create/Nexa---ML
- Issues: Open an issue on GitHub
