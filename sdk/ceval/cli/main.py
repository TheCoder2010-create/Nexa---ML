"""CLI tool for CEval."""

import typer
from rich.console import Console
from rich.table import Table
import asyncio
from typing import Optional

app = typer.Typer(help="CEval - Continuous Evaluation Platform for LLMs")
console = Console()


@app.command()
def init():
    """Initialize the database."""
    from ceval.db import init_db

    console.print("[bold green]Initializing database...[/bold green]")
    try:
        init_db()
        console.print("[bold green]✓[/bold green] Database initialized successfully")
    except Exception as e:
        console.print(f"[bold red]✗[/bold red] Error: {e}")
        raise typer.Exit(1)


@app.command()
def serve(
    host: str = typer.Option("0.0.0.0", help="Host to bind to"),
    port: int = typer.Option(8000, help="Port to bind to"),
    reload: bool = typer.Option(False, help="Enable auto-reload"),
):
    """Start the API server."""
    import uvicorn

    console.print(f"[bold green]Starting CEval API server on {host}:{port}[/bold green]")
    uvicorn.run(
        "ceval.api.main:app",
        host=host,
        port=port,
        reload=reload,
    )


@app.command()
def run(
    prompt: str = typer.Argument(..., help="Input prompt"),
    response: str = typer.Argument(..., help="LLM response"),
    model: str = typer.Option("gpt-4o", help="Model name"),
    domain: Optional[str] = typer.Option(None, help="Domain classification"),
):
    """Run evaluation on a prompt/response pair."""
    from ceval.db import SessionLocal
    from ceval.orchestrator import EvaluationOrchestrator

    console.print("[bold blue]Running evaluation...[/bold blue]")

    async def _run():
        db = SessionLocal()
        try:
            orchestrator = EvaluationOrchestrator(db)
            eval_run = await orchestrator.evaluate(
                prompt=prompt,
                response=response,
                model_name=model,
                domain=domain,
            )

            # Display results
            table = Table(title=f"Evaluation Results (ID: {eval_run.run_id})")
            table.add_column("Metric", style="cyan")
            table.add_column("Score", style="magenta")
            table.add_column("Threshold", style="yellow")
            table.add_column("Passed", style="green")

            for metric in eval_run.metrics:
                passed_str = "✓" if metric.passed else "✗" if metric.passed is False else "N/A"
                table.add_row(
                    metric.metric_name,
                    f"{metric.score:.3f}",
                    f"{metric.threshold:.3f}" if metric.threshold else "N/A",
                    passed_str,
                )

            console.print(table)

        finally:
            db.close()

    asyncio.run(_run())


@app.command()
def drift(
    metric: str = typer.Argument(..., help="Metric name to analyze"),
    domain: Optional[str] = typer.Option(None, help="Domain filter"),
    model: Optional[str] = typer.Option(None, help="Model filter"),
    window_hours: int = typer.Option(24, help="Time window in hours"),
):
    """Analyze drift for a metric."""
    from ceval.db import SessionLocal
    from ceval.drift import DriftDetector

    console.print(f"[bold blue]Analyzing drift for {metric}...[/bold blue]")

    db = SessionLocal()
    try:
        detector = DriftDetector(db)
        result = detector.detect_drift(
            metric_name=metric,
            domain=domain,
            model_name=model,
            window_hours=window_hours,
        )

        if result["drift_detected"]:
            console.print(f"[bold red]⚠ Drift detected![/bold red]")
        else:
            console.print(f"[bold green]✓ No drift detected[/bold green]")

        table = Table(title="Drift Analysis")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="magenta")

        for key, value in result.items():
            if isinstance(value, float):
                table.add_row(key, f"{value:.4f}")
            else:
                table.add_row(key, str(value))

        console.print(table)

    finally:
        db.close()


@app.command()
def alerts(
    domain: Optional[str] = typer.Option(None, help="Domain filter"),
    severity: Optional[str] = typer.Option(None, help="Severity filter"),
):
    """List active alerts."""
    from ceval.db import SessionLocal
    from ceval.alerts import AlertManager

    console.print("[bold blue]Fetching active alerts...[/bold blue]")

    db = SessionLocal()
    try:
        manager = AlertManager(db)
        active_alerts = manager.get_active_alerts(domain=domain, severity=severity)

        if not active_alerts:
            console.print("[bold green]No active alerts[/bold green]")
            return

        table = Table(title=f"Active Alerts ({len(active_alerts)})")
        table.add_column("ID", style="cyan")
        table.add_column("Type", style="yellow")
        table.add_column("Severity", style="red")
        table.add_column("Metric", style="magenta")
        table.add_column("Message", style="white")

        for alert in active_alerts:
            table.add_row(
                alert.alert_id[:8],
                alert.alert_type,
                alert.severity,
                alert.metric_name,
                alert.message[:50] + "..." if len(alert.message) > 50 else alert.message,
            )

        console.print(table)

    finally:
        db.close()


if __name__ == "__main__":
    app()
