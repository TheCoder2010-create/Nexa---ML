"""Alert management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from ceval.api.schemas import AlertSchema
from ceval.db import get_db
from ceval.alerts import AlertManager

router = APIRouter()


@router.get("/alerts", response_model=List[AlertSchema])
async def list_alerts(
    domain: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """List active alerts."""
    manager = AlertManager(db)
    alerts = manager.get_active_alerts(domain=domain, severity=severity)

    return [AlertSchema.model_validate(alert) for alert in alerts]


@router.post("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(
    alert_id: str,
    db: Session = Depends(get_db),
):
    """Acknowledge an alert."""
    manager = AlertManager(db)
    alert = manager.acknowledge_alert(alert_id)

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    return AlertSchema.model_validate(alert)


@router.post("/alerts/{alert_id}/resolve")
async def resolve_alert(
    alert_id: str,
    db: Session = Depends(get_db),
):
    """Resolve an alert."""
    manager = AlertManager(db)
    alert = manager.resolve_alert(alert_id)

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    return AlertSchema.model_validate(alert)


@router.post("/alerts/process")
async def process_pending_alerts(
    db: Session = Depends(get_db),
):
    """Process and send all pending alerts."""
    manager = AlertManager(db)
    count = await manager.process_pending_alerts()

    return {"processed": count}
