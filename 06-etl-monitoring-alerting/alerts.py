import logging
import json
import urllib.request

logger = logging.getLogger(__name__)

class AlertManager:
    def __init__(self, email_recipient="devops-alerts@company.com", webhook_url=None):
        self.email_recipient = email_recipient
        self.webhook_url = webhook_url or "https://api.zoom.us/v2/webhooks/mock_channel"

    def send_alert(self, subject, message, alert_level="ERROR"):
        """Dispatches warnings across email logs and webhook structures."""
        logger.warning(f"[{alert_level} ALERT] Triggering notification system...")
        
        # 1. Email Alert Simulation
        self._send_mock_email(subject, message, alert_level)
        
        # 2. Slack/Zoom Webhook Simulation
        self._send_mock_webhook(subject, message, alert_level)

    def _send_mock_email(self, subject, message, alert_level):
        print(f"\n---> [EMAIL DISPATCH] To: {self.email_recipient}")
        print(f"     Subject: [{alert_level}] {subject}")
        print(f"     Content: {message}")
        print(f"---> [EMAIL DISPATCH] Status: SENT successfully\n")

    def _send_mock_webhook(self, subject, message, alert_level):
        payload = {
            "text": f":warning: *[{alert_level}] ETL Alert Triggered* :warning:\n*Summary:* {subject}\n*Details:* {message}"
        }
        
        print(f"---> [WEBHOOK DISPATCH] Target: {self.webhook_url}")
        print(f"     Payload: {json.dumps(payload, indent=2)}")
        print(f"---> [WEBHOOK DISPATCH] Status: 200 OK (Sent to Chat Channel)\n")
        
        # Note: In a real system, you'd make a request like:
        # req = urllib.request.Request(self.webhook_url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
        # urllib.request.urlopen(req)
