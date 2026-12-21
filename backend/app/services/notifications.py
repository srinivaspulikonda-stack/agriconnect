from typing import Optional
from sqlalchemy.orm import Session

from app.models import Notification


def create_notification(
    db: Session,
    *,
    user_id: int,
    notif_type: str,
    title: str,
    message: str,
    link_url: Optional[str] = None,
) -> Notification:
    notif = Notification(
        user_id=user_id,
        type=notif_type,
        title=title,
        message=message,
        link_url=link_url,
        is_read=False,
    )
    db.add(notif)
    return notif
