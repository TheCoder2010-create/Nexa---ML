"""Alert manager for notifications."""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
import httpx
from datetime import datetime

from ceval.db.models import Alert
from ceval.config import settings


class AlertManager:
    """Manages alerts and notifications."""

    def __init__(self, db: Session):
        """Initialize alert manager."""
        self.db = db

    async def process_pending_alerts(self) -> int:
        """Process all pending (unnotified) alerts."""
        alerts = (
            self.db.query(Alert)
            .filter(Alert.status == "active")
            .filter(Alert.notified == False)
            .all()
        )

        count = 0
        for alert in alerts:
            await self.send_alert(alert)
            count += 1

        return count

    async def send_alert(self, alert: Alert) -> None:
        """Send alert via configured channels."""
        channels = []

        # Send to Slack if configured
        if settings.slack_webhook_url:
            try:
                await self._send_slack(alert)
                channels.append("slack")
            except Exception as e:
                print(f"Failed to send Slack alert: {e}")

        # Send to email if configured
        if settings.alert_email_to:
            try:
                await self._send_email(alert)
                channels.append("email")
            except Exception as e:
                print(f"Failed to send email alert: {e}")

        # Mark as notified
        alert.notified = True
        alert.notification_channels = channels
        self.db.commit()

    async def _send_slack(self, alert: Alert) -> None:
        """Send alert to Slack."""
        if not settings.slack_webhook_url:
            return

        # Format message
        color = {
            "low": "#36a64f",
            "medium": "#ff9900",
            "high": "#ff0000",
            "critical": "#8b0000",
        }.get(alert.severity, "#808080")

        payload = {
            "attachments": [
                {
                    "color": color,
                    "title": f"🚨 CEval Alert: {alert.alert_type.upper()}",
                    "text": alert.message,
                    "fields": [
                        {
                            "title": "Severity",
                            "value": alert.severity.upper(),
                            "short": True,
                        },
                        {
                            "title": "Metric",
                            "value": alert.metric_name,
                            "short": True,
                        },
                        {
                            "title": "Domain",
                            "value": alert.domain or "N/A",
                            "short": True,
                        },
                        {
                            "title": "Model",
                            "value": alert.model_name or "N/A",
                            "short": True,
                        },
                    ],
                    "footer": "CEval Platform",
                    "ts": int(alert.created_at.timestamp()),
                }
            ]
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                settings.slack_webhook_url,
                json=payload,
                timeout=10.0,
            )
            response.raise_for_status()

    async def _send_email(self, alert: Alert) -> None:
        """Send alert via email."""
        # Placeholder - would integrate with email service (SendGrid, SES, etc.)
        print(f"Email alert: {alert.message}")

    def acknowledge_alert(self, alert_id: str) -> Optional[Alert]:
        """Acknowledge an alert."""
        alert = self.db.query(Alert).filter(Alert.alert_id == alert_id).first()

        if alert:
            alert.status = "acknowledged"
            alert.acknowledged_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(alert)

        return alert

    def resolve_alert(self, alert_id: str) -> Optional[Alert]:
        """Resolve an alert."""
        alert = self.db.query(Alert).filter(Alert.alert_id == alert_id).first()

        if alert:
            alert.status = "resolved"
            alert.resolved_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(alert)

        return alert

    def get_active_alerts(
        self, domain: Optional[str] = None, severity: Optional[str] = None
    ) -> List[Alert]:
        """Get active alerts."""
        query = self.db.query(Alert).filter(Alert.status == "active")

        if domain:
            query = query.filter(Alert.domain == domain)

        if severity:
            query = query.filter(Alert.severity == severity)

        return query.order_by(Alert.created_at.desc()).all()
