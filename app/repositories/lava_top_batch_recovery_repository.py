from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.lava_top_batch_recovery import (
    LavaTopBatchCheckpoint,
    LavaTopBatchEvidence,
    ProviderRecoveryIncident,
    ProviderRecoveryNotification,
)


def get_checkpoint(db: Session) -> LavaTopBatchCheckpoint | None:
    return db.get(LavaTopBatchCheckpoint, 1)


def initialize_checkpoint(
    db: Session, *, start_at: datetime, now: datetime
) -> LavaTopBatchCheckpoint:
    checkpoint = LavaTopBatchCheckpoint(id=1, start_at=start_at, created_at=now)
    db.add(checkpoint)
    return checkpoint


def record_evidence(
    db: Session,
    *,
    invoice_id: str,
    condition: str,
    sale_id: int | None,
    executed_at: datetime,
    amount: Decimal,
    currency: str,
    now: datetime,
) -> None:
    evidence = db.get(
        LavaTopBatchEvidence, (invoice_id, condition), with_for_update=True
    )
    if evidence is None:
        evidence = LavaTopBatchEvidence(
            invoice_id=invoice_id,
            condition=condition,
            sale_id=sale_id,
            executed_at=executed_at,
            amount=amount,
            currency=currency,
            first_observed_at=now,
            last_observed_at=now,
        )
        db.add(evidence)
    else:
        recorded_at = evidence.executed_at
        if recorded_at.tzinfo is None:
            recorded_at = recorded_at.replace(tzinfo=UTC)
        if (recorded_at, evidence.amount, evidence.currency, evidence.sale_id) != (
            executed_at,
            amount,
            currency,
            sale_id,
        ):
            evidence.executed_at = executed_at
            evidence.amount = amount
            evidence.currency = currency
            evidence.sale_id = sale_id
            evidence.reviewed_at = None
    evidence.last_observed_at = now


def has_open_evidence(db: Session, condition: str) -> bool:
    return bool(
        db.scalar(
            select(
                select(LavaTopBatchEvidence)
                .where(
                    LavaTopBatchEvidence.condition == condition,
                    LavaTopBatchEvidence.reviewed_at.is_(None),
                )
                .exists()
            )
        )
    )


def observe_incident(
    db: Session, condition: str, *, present: bool, now: datetime
) -> None:
    incident = db.scalar(
        select(ProviderRecoveryIncident)
        .where(
            ProviderRecoveryIncident.provider == "lava_top",
            ProviderRecoveryIncident.condition == condition,
            ProviderRecoveryIncident.resolved_at.is_(None),
        )
        .with_for_update()
    )
    if incident is not None:
        if present:
            incident.last_observed_at = now
        else:
            incident.resolved_at = now
    elif present:
        incident = ProviderRecoveryIncident(
            provider="lava_top",
            condition=condition,
            first_detected_at=now,
            last_observed_at=now,
        )
        db.add(incident)
        db.flush()
        db.add_all(
            [
                ProviderRecoveryNotification(
                    incident_id=incident.id, channel=channel, next_attempt_at=now
                )
                for channel in ("telegram", "smtp")
            ]
        )
