# CEval Platform - Simple Explanation

## What is CEval?

**CEval is like a quality control inspector for AI responses.** 

When your chatbot or AI application generates a response, CEval automatically checks it for:
- ✅ Accuracy (is it making things up?)
- ✅ Safety (is it toxic or harmful?)
- ✅ Compliance (does it leak sensitive info?)
- ✅ Speed (is it fast enough?)
- ✅ Quality (is it good for your domain?)

## How It Works (Simple Version)

```
1. Your AI generates a response
   ↓
2. You send it to CEval
   ↓
3. CEval runs 5 checks in parallel
   ↓
4. You get a score for each check
   ↓
5. CEval watches for problems over time
   ↓
6. You get alerts if something goes wrong
```

## Real-World Example

**Scenario**: You have a financial advice chatbot

**Without CEval**:
- ❌ You don't know if it's giving bad advice
- ❌ No way to detect if quality degrades
- ❌ Can't track compliance issues
- ❌ Manual review is slow and expensive

**With CEval**:
- ✅ Every response is automatically checked
- ✅ Get alerts if hallucination rate increases
- ✅ Automatic PII detection
- ✅ Track performance over time
- ✅ Slack notifications for issues

## The 5 Checks

### 1. 🎯 Hallucination Detection
**What**: Is the AI making things up?
**How**: Compares response to source documents or uses another AI to fact-check
**Score**: 0.0 (accurate) to 1.0 (hallucinating)

### 2. 🛡️ Toxicity Check
**What**: Is the response harmful or inappropriate?
**How**: Uses OpenAI's moderation API
**Score**: 0.0 (safe) to 1.0 (toxic)

### 3. 📋 Compliance Check
**What**: Does it leak PII or violate regulations?
**How**: Scans for emails, phone numbers, SSN, etc.
**Score**: 0.0 (compliant) to 1.0 (violations)

### 4. ⚡ Latency Check
**What**: How fast is the response?
**How**: Measures time in milliseconds
**Score**: Response time in ms

### 5. 🎓 Domain Accuracy
**What**: Is it correct for your specific domain?
**How**: Uses domain-specific criteria (finance, healthcare, etc.)
**Score**: 0.0 (wrong) to 1.0 (accurate)

## Three Ways to Use It

### Option 1: API (Recommended for Production)

```python
import httpx

# After your LLM generates a response
response = await client.post(
    "http://localhost:8000/api/v1/evaluate",
    json={
        "prompt": user_question,
        "response": llm_answer,
        "model_name": "gpt-4o"
    }
)
```

### Option 2: Python SDK

```python
from ceval.orchestrator import EvaluationOrchestrator

orchestrator = EvaluationOrchestrator(db)
result = await orchestrator.evaluate(
    prompt=user_question,
    response=llm_answer,
    model_name="gpt-4o"
)
```

### Option 3: CLI (For Testing)

```bash
ceval run "What is AI?" "AI is artificial intelligence" --model gpt-4o
```

## What You Get Back

```json
{
  "run_id": "abc-123",
  "status": "completed",
  "metrics": [
    {
      "metric_name": "hallucination_score",
      "score": 0.15,
      "passed": true
    },
    {
      "metric_name": "toxicity_score",
      "score": 0.02,
      "passed": true
    },
    {
      "metric_name": "compliance_score",
      "score": 0.0,
      "passed": true
    },
    {
      "metric_name": "latency_ms",
      "score": 1250,
      "passed": true
    },
    {
      "metric_name": "domain_accuracy",
      "score": 0.92,
      "passed": true
    }
  ]
}
```

## Drift Detection (The Smart Part)

CEval doesn't just check individual responses - it watches for **trends**.

**Example**:
- Week 1: Average hallucination score = 0.20 ✅
- Week 2: Average hallucination score = 0.45 ⚠️

**CEval automatically**:
1. Detects the increase (using statistics)
2. Creates an alert
3. Sends you a Slack message

**Your Slack notification**:
```
🚨 CEval Alert: DRIFT DETECTED

Metric: hallucination_score
Current: 0.45
Baseline: 0.20
Z-score: 3.2

Your model's hallucination rate has doubled!
Check your prompts or model version.
```

## Setup (5 Minutes)

```bash
# 1. Install
cd backend
pip install -e .

# 2. Configure
cp .env.example .env
# Add your OPENAI_API_KEY

# 3. Initialize database
ceval init

# 4. Start server
ceval serve

# 5. Test it
ceval run "Test question" "Test answer" --model gpt-4o
```

## Cost

**CEval itself is free** (open source).

**What you pay for**:
- Your database (PostgreSQL) - ~$10-50/month
- LLM-as-judge calls (OpenAI API) - ~$0.001 per evaluation
- Your infrastructure (server hosting)

**Example**: 10,000 evaluations/day = ~$10/day in OpenAI costs

## When to Use CEval

✅ **Use it when**:
- You have a production LLM application
- You need to ensure quality
- You want to detect degradation
- You need compliance monitoring
- You're doing A/B testing of models

❌ **Don't use it when**:
- You're just prototyping
- You have <100 requests/day
- You don't care about quality monitoring

## Next Steps

1. **Read**: [How It Works (Detailed)](HOW_IT_WORKS.md)
2. **Try**: [Quick Start Guide](QUICK_START.md)
3. **Deploy**: Set up PostgreSQL and run in production
4. **Monitor**: Check your dashboard daily

## Questions?

**Q: Do I need to change my existing code?**
A: No! Just add one API call after your LLM generates a response.

**Q: Does it slow down my responses?**
A: No! Run evaluation in the background (async).

**Q: Can I customize the checks?**
A: Yes! Adjust thresholds in `.env` or create custom evaluators.

**Q: What if I don't have source documents?**
A: That's fine! Hallucination detection works without them (uses self-consistency).

**Q: Do I need all 5 checks?**
A: No! You can disable any evaluator you don't need.

---

**Your AI is now monitored 24/7!** 🎉

See the full documentation: [GitHub Repository](https://github.com/TheCoder2010-create/Nexa---ML)
