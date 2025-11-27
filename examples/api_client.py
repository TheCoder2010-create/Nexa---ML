"""Example: API client usage."""

import httpx
import asyncio


async def example_api_client():
    """Example: Using the CEval API."""
    
    base_url = "http://localhost:8000/api/v1"
    
    async with httpx.AsyncClient() as client:
        # Submit evaluation
        print("=== Submitting Evaluation ===")
        response = await client.post(
            f"{base_url}/evaluate",
            json={
                "prompt": "What is machine learning?",
                "response": "Machine learning is a subset of AI that enables systems to learn from data.",
                "model_name": "gpt-4o",
                "domain": "general",
            },
        )
        
        result = response.json()
        run_id = result["run_id"]
        print(f"Evaluation ID: {run_id}")
        print(f"Status: {result['status']}")
        
        # Get evaluation results
        print("\n=== Fetching Results ===")
        response = await client.get(f"{base_url}/evaluate/{run_id}")
        result = response.json()
        
        print("Metrics:")
        for metric in result["metrics"]:
            print(f"  - {metric['metric_name']}: {metric['score']:.3f}")
        
        # Check drift
        print("\n=== Checking Drift ===")
        response = await client.get(
            f"{base_url}/metrics/drift",
            params={
                "metric_name": "hallucination_score",
                "window_hours": 24,
            },
        )
        
        drift = response.json()
        print(f"Drift detected: {drift['drift_detected']}")
        if drift.get('z_score'):
            print(f"Z-score: {drift['z_score']:.2f}")
        
        # List alerts
        print("\n=== Fetching Alerts ===")
        response = await client.get(f"{base_url}/alerts")
        alerts = response.json()
        
        print(f"Active alerts: {len(alerts)}")
        for alert in alerts[:3]:  # Show first 3
            print(f"  - {alert['severity'].upper()}: {alert['message']}")


if __name__ == "__main__":
    asyncio.run(example_api_client())
