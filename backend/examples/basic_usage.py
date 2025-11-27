"""Example usage script for CEval."""

import asyncio
from ceval.db import SessionLocal, init_db
from ceval.orchestrator import EvaluationOrchestrator


async def example_evaluation():
    """Example: Run a simple evaluation."""
    
    # Initialize database (first time only)
    print("Initializing database...")
    init_db()
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Create orchestrator
        orchestrator = EvaluationOrchestrator(db)
        
        # Example 1: Financial QA
        print("\n=== Example 1: Financial QA ===")
        eval_run = await orchestrator.evaluate(
            prompt="What is compound interest?",
            response="Compound interest is interest calculated on the initial principal and also on the accumulated interest from previous periods.",
            model_name="gpt-4o",
            domain="finance",
        )
        
        print(f"Evaluation ID: {eval_run.run_id}")
        print(f"Status: {eval_run.status}")
        print("\nMetrics:")
        for metric in eval_run.metrics:
            print(f"  - {metric.metric_name}: {metric.score:.3f} (passed: {metric.passed})")
        
        # Example 2: With source documents (hallucination check)
        print("\n=== Example 2: Grounded Response ===")
        eval_run = await orchestrator.evaluate(
            prompt="What are the benefits of exercise?",
            response="Exercise improves cardiovascular health, strengthens muscles, and boosts mental well-being.",
            model_name="gpt-4o",
            context={
                "sources": [
                    "Regular exercise improves heart health and circulation.",
                    "Physical activity strengthens muscles and bones.",
                    "Exercise releases endorphins that improve mood.",
                ]
            },
        )
        
        print(f"Evaluation ID: {eval_run.run_id}")
        print("\nMetrics:")
        for metric in eval_run.metrics:
            print(f"  - {metric.metric_name}: {metric.score:.3f}")
        
        # Example 3: With latency tracking
        print("\n=== Example 3: With Latency ===")
        eval_run = await orchestrator.evaluate(
            prompt="Explain quantum computing",
            response="Quantum computing uses quantum bits (qubits) to perform computations.",
            model_name="gpt-4o",
            context={
                "latency_ms": 1250,
                "ttft_ms": 150,
            },
        )
        
        print(f"Evaluation ID: {eval_run.run_id}")
        latency_metric = next(m for m in eval_run.metrics if m.metric_name == "latency_ms")
        print(f"Latency: {latency_metric.score}ms (passed: {latency_metric.passed})")
        
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(example_evaluation())
