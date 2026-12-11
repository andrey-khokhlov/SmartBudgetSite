from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, StrictBool


class NormalizedBookingConfirmedEvent(BaseModel):
    """
    Provider-agnostic normalized booking confirmation event.

    Business rules:
    - Internal services must consume normalized events instead of
      raw provider payloads.
    - This schema acts as a stable integration boundary between
      external webhook providers and internal lifecycle services.

    Side effects:
    - None. Pure transport/normalization schema.

    Invariants / restrictions:
    - provider_event_uri must uniquely identify the provider-side event.
    - occurred_at must represent provider event creation/confirmation time.
    """

    provider: str
    provider_event_uri: str
    provider_invitee_uri: str | None = None
    occurred_at: datetime | None = None
    correlation: str | None = None
    invitee_status: str | None = None
    old_invitee_uri: str | None = None
    new_invitee_uri: str | None = None


class NormalizedBookingCanceledEvent(BaseModel):
    provider_event_uri: str
    provider_invitee_uri: str
    invitee_status: str
    rescheduled: StrictBool | None = None
    new_invitee_uri: str | None = None
    reason: str | None = None


class PaymentOutcome(StrEnum):
    SUCCESS = "success"
    FAILED = "failed"


class NormalizedPaymentEvent(BaseModel):
    """Provider-independent authoritative payment result."""

    provider: str
    external_payment_id: str
    outcome: PaymentOutcome
    amount: Decimal | None = None
    currency: str | None = None
