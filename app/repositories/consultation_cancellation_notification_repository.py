from datetime import datetime

from sqlalchemy import or_, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from app.models.consultation_cancellation_notification import (
    ConsultationCancellationNotification as Notification,
)


def cancellation_notification_exists(
    db: Session, *, invitee_uri: str, recipient_type: str, recipient_reference: str
) -> bool:
    return (
        db.scalar(
            select(Notification.id).where(
                Notification.provider_invitee_uri == invitee_uri,
                Notification.recipient_type == recipient_type,
                Notification.recipient_reference == recipient_reference,
            )
        )
        is not None
    )


def enqueue_cancellation_notification(
    db: Session,
    *,
    invitee_uri: str,
    consultant_reference: str,
    recipient_type: str,
    recipient_reference: str,
    recipient_email: str,
    text_body: str,
    now: datetime,
) -> None:
    insert = sqlite_insert if db.get_bind().dialect.name == "sqlite" else pg_insert
    statement = (
        insert(Notification)
        .values(
            provider_invitee_uri=invitee_uri,
            consultant_reference=consultant_reference,
            recipient_type=recipient_type,
            recipient_reference=recipient_reference,
            recipient_email=recipient_email,
            text_body=text_body,
            next_attempt_at=now,
        )
        .on_conflict_do_nothing(
            index_elements=[
                "provider_invitee_uri",
                "recipient_type",
                "recipient_reference",
            ]
        )
    )
    db.execute(statement)


def read_dispatch_candidates(
    db: Session, *, now: datetime, ambiguous_before: datetime, limit: int
) -> list[int]:
    return list(
        db.scalars(
            select(Notification.id)
            .where(
                or_(
                    (Notification.status == "pending")
                    & or_(
                        Notification.next_attempt_at <= now,
                        Notification.ambiguous_since <= ambiguous_before,
                    ),
                    (Notification.status == "sending")
                    & (Notification.next_attempt_at <= now),
                )
            )
            .order_by(Notification.next_attempt_at, Notification.id)
            .limit(limit)
        )
    )


def lock_notification(db: Session, notification_id: int) -> Notification | None:
    return db.get(
        Notification, notification_id, with_for_update=True, populate_existing=True
    )
