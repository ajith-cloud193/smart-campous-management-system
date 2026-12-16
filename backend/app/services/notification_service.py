from app.extensions import db, socketio
from app.models.operations import Notification


def create_notification(
    user_id: int,
    title: str,
    message: str,
    notification_type: str = "info",
    link: str | None = None,
    commit: bool = False,
) -> Notification:
    """Persist a notification and push a live WebSocket event to the user room."""
    note = Notification(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type,
        link=link,
    )
    db.session.add(note)
    if commit:
        db.session.commit()
    try:
        socketio.emit(
            "notification:new",
            {
                "user_id": user_id,
                "title": title,
                "message": message,
                "notification_type": notification_type,
                "link": link,
            },
            room=f"user_{user_id}",
        )
    except Exception:
        pass
    return note
