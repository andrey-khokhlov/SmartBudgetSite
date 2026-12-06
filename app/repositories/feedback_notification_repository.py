from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session, aliased

from app.models.feedback_notification import FeedbackNotification


def enqueue_feedback_notifications(
    db: Session, *, feedback_id: int, now: datetime
) -> None:
    table = FeedbackNotification.__table__
    insert = pg_insert if db.get_bind().dialect.name == "postgresql" else sqlite_insert
    db.execute(
        insert(table)
        .values(
            [
                {"feedback_id": feedback_id, "channel": "smtp", "next_attempt_at": now},
                {
                    "feedback_id": feedback_id,
                    "channel": "telegram",
                    "next_attempt_at": now,
                },
            ]
        )
        .on_conflict_do_nothing(index_elements=["feedback_id", "channel"])
    )


def read_feedback_dispatch_candidates(
    db: Session, *, now: datetime, limit: int
) -> list[int]:
    notification = FeedbackNotification
    sibling = aliased(notification)
    active_send = (
        select(sibling.id)
        .where(
            sibling.feedback_id == notification.feedback_id,
            sibling.status == "sending",
            sibling.next_attempt_at > now,
        )
        .exists()
    )
    return list(
        db.scalars(
            select(notification.feedback_id)
            .where(
                notification.status.in_(("pending", "sending")),
                notification.next_attempt_at <= now,
                ~active_send,
            )
            .group_by(notification.feedback_id)
            .order_by(func.min(notification.next_attempt_at), notification.feedback_id)
            .limit(limit)
        )
    )


def lock_feedback_notifications(
    db: Session, feedback_id: int
) -> list[FeedbackNotification]:
    return list(
        db.scalars(
            select(FeedbackNotification)
            .where(FeedbackNotification.feedback_id == feedback_id)
            .order_by(FeedbackNotification.channel)
            .execution_options(populate_existing=True)
            .with_for_update()
        )
    )
