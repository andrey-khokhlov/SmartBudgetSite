from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from enum import StrEnum
from uuid import UUID

import httpx

from app.core.config import settings


class LavaTopProviderError(Exception):
    """Base error for controlled Lava.top provider failures."""


class LavaTopConfigurationError(LavaTopProviderError):
    """Raised when required Lava.top server configuration is absent."""


class LavaTopRequestError(LavaTopProviderError):
    """Raised when Lava.top cannot successfully process the invoice request."""

    def __init__(self, message: str, *, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


class LavaTopRateLimitError(LavaTopRequestError):
    """Raised when the invoice lookup is rate limited."""

    def __init__(self, retry_after: str | None):
        super().__init__("Lava.top invoice lookup was rate limited.", status_code=429)
        self.retry_after = retry_after


class LavaTopResponseError(LavaTopProviderError):
    """Raised when Lava.top returns an unusable success response."""


@dataclass(frozen=True)
class LavaTopInvoice:
    invoice_id: str
    payment_url: str


class LavaTopInvoiceStatus(StrEnum):
    NEW = "NEW"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


@dataclass(frozen=True)
class LavaTopInvoiceDetails:
    invoice_id: str
    status: LavaTopInvoiceStatus
    amount: Decimal | None = None
    currency: str | None = None


@dataclass(frozen=True)
class LavaTopCompletedInvoice:
    invoice_id: str
    executed_at: datetime
    amount: Decimal
    currency: str


@dataclass(frozen=True)
class LavaTopCompletedPage:
    items: tuple[LavaTopCompletedInvoice, ...]
    page: int
    size: int
    total: int


def create_invoice(
    *,
    email: str,
    offer_id: str,
    currency: str,
    amount: Decimal,
    successful_return_url: str | None = None,
    failure_return_url: str | None = None,
    cancel_return_url: str | None = None,
) -> LavaTopInvoice:
    """Create a hosted Lava.top invoice using server-owned credentials."""

    api_key = (settings.LAVA_TOP_API_KEY or "").strip()
    if not api_key:
        raise LavaTopConfigurationError("Lava.top API key is not configured.")

    payload = {
        "email": email,
        "offerId": offer_id,
        "currency": currency,
        "amount": float(amount),
    }
    return_urls = {
        "successful_return_url": successful_return_url,
        "failure_return_url": failure_return_url,
        "cancel_return_url": cancel_return_url,
    }
    payload.update({key: url for key, url in return_urls.items() if url is not None})

    try:
        response = httpx.post(
            f"{settings.LAVA_TOP_API_BASE_URL.rstrip('/')}/api/v3/invoice",
            headers={"X-Api-Key": api_key},
            json=payload,
            timeout=httpx.Timeout(10.0, connect=5.0),
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise LavaTopRequestError("Lava.top invoice creation failed.") from exc

    try:
        payload = response.json()
        invoice_id = payload["id"]
        payment_url = payload["paymentUrl"]
    except (ValueError, KeyError, TypeError) as exc:
        raise LavaTopResponseError(
            "Lava.top returned an invalid invoice response."
        ) from exc

    if not isinstance(invoice_id, str) or not invoice_id.strip():
        raise LavaTopResponseError("Lava.top returned an invalid invoice id.")
    if not isinstance(payment_url, str) or not payment_url.strip():
        raise LavaTopResponseError("Lava.top returned an invalid payment URL.")

    return LavaTopInvoice(invoice_id=invoice_id, payment_url=payment_url)


def _read_invoice_json(path: str, **request_options):
    api_key = (settings.LAVA_TOP_API_KEY or "").strip()
    if not api_key:
        raise LavaTopConfigurationError("Lava.top API key is not configured.")

    url = f"{settings.LAVA_TOP_API_BASE_URL.rstrip('/')}{path}"
    try:
        response = httpx.get(
            url,
            headers={"X-Api-Key": api_key},
            timeout=httpx.Timeout(10.0, connect=5.0),
            **request_options,
        )
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 429:
            raise LavaTopRateLimitError(
                exc.response.headers.get("Retry-After")
            ) from exc
        raise LavaTopRequestError(
            "Lava.top invoice lookup failed.", status_code=exc.response.status_code
        ) from exc
    except httpx.RequestError as exc:
        raise LavaTopRequestError("Lava.top invoice lookup failed.") from exc
    try:
        return response.json(parse_float=Decimal)
    except ValueError as exc:
        raise LavaTopResponseError("Lava.top returned invalid invoice JSON.") from exc


def get_invoice(invoice_id: str) -> LavaTopInvoiceDetails:
    """Retrieve one Lava.top invoice by its exact provider identity."""

    normalized_invoice_id = invoice_id.strip()
    if not normalized_invoice_id:
        raise ValueError("Lava.top invoice id must not be empty.")

    try:
        payload = _read_invoice_json(f"/api/v2/invoices/{normalized_invoice_id}")
        returned_id = payload["id"]
        invoice_status = LavaTopInvoiceStatus(str(payload["status"]).upper())
        receipt = payload.get("receipt")
        amount = (
            Decimal(str(receipt["amount"]))
            if isinstance(receipt, dict) and receipt.get("amount") is not None
            else None
        )
        currency = receipt.get("currency") if isinstance(receipt, dict) else None
    except (InvalidOperation, ValueError, KeyError, TypeError) as exc:
        raise LavaTopResponseError(
            "Lava.top returned an invalid invoice lookup response."
        ) from exc

    if returned_id != normalized_invoice_id:
        raise LavaTopResponseError("Lava.top returned a different invoice identity.")
    if amount is not None and not amount.is_finite():
        raise LavaTopResponseError("Lava.top returned an invalid amount.")
    if currency is not None and (not isinstance(currency, str) or len(currency) != 3):
        raise LavaTopResponseError("Lava.top returned an invalid currency.")

    return LavaTopInvoiceDetails(
        invoice_id=returned_id,
        status=invoice_status,
        amount=amount,
        currency=currency.upper() if currency is not None else None,
    )


def list_completed_invoices(
    begin: datetime, end: datetime, *, page: int, size: int
) -> LavaTopCompletedPage:
    """Read one page of completed invoices without retaining buyer details."""
    if begin.utcoffset() is None or end.utcoffset() is None or begin >= end:
        raise ValueError(
            "A Lava.top invoice list requires explicit ordered time boundaries."
        )
    payload = _read_invoice_json(
        "/api/v2/invoices",
        params={
            "beginDate": begin.astimezone(UTC).isoformat().replace("+00:00", "Z"),
            "endDate": end.astimezone(UTC).isoformat().replace("+00:00", "Z"),
            "invoiceStatuses": "COMPLETED",
            "page": page,
            "size": size,
        },
    )
    try:
        items = payload["items"]
        returned_page, returned_size, total = (
            payload["page"],
            payload["size"],
            payload["total"],
        )
        if not isinstance(items, list) or len(items) > size:
            raise ValueError
        if any(
            type(value) is not int or value < 0
            for value in (returned_page, returned_size, total)
        ):
            raise ValueError
        return LavaTopCompletedPage(
            tuple(_parse_completed_invoice(item) for item in items),
            returned_page,
            returned_size,
            total,
        )
    except (InvalidOperation, KeyError, TypeError, ValueError, OverflowError) as exc:
        raise LavaTopResponseError(
            "Lava.top returned invalid completed invoice evidence."
        ) from exc


def _parse_completed_invoice(record: dict) -> LavaTopCompletedInvoice:
    invoice_id = record["id"]
    if not isinstance(invoice_id, str) or str(UUID(invoice_id)) != invoice_id.lower():
        raise ValueError
    if record["status"] != LavaTopInvoiceStatus.COMPLETED:
        raise ValueError
    executed = datetime.fromisoformat(record["datetime"])
    if executed.utcoffset() is None:
        raise ValueError
    receipt = record["receipt"]
    amount = Decimal(str(receipt["amount"]))
    currency = receipt["currency"]
    if not amount.is_finite() or not 0 <= amount < Decimal("1e16"):
        raise ValueError
    if amount != amount.quantize(Decimal("0.00000001")):
        raise ValueError
    if (
        not isinstance(currency, str)
        or len(currency) != 3
        or not (currency.isascii() and currency.isalpha())
    ):
        raise ValueError
    return LavaTopCompletedInvoice(
        invoice_id, executed.astimezone(UTC), amount, currency.upper()
    )
