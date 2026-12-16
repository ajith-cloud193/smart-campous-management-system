from flask import current_app
from flask_mail import Message

from app.extensions import mail


def send_email(subject: str, recipients: list[str], body: str) -> bool:
    """Send transactional email notification safely without crashing request flow."""
    if not recipients:
        return False
    try:
        msg = Message(
            subject=f"[Smart Campus] {subject}",
            recipients=recipients,
            body=body,
            sender=current_app.config.get("MAIL_DEFAULT_SENDER"),
        )
        mail.send(msg)
        return True
    except Exception as exc:
        current_app.logger.warning("Email send skipped/failed: %s", exc)
        return False
