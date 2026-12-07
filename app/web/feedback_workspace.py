import json
from dataclasses import dataclass
from hashlib import sha256
from secrets import token_hex
from time import time
from typing import Literal
from urllib.parse import quote, urlencode

from fastapi import HTTPException, Query, Request
from starlette.responses import Response

from app.core.config import settings
from app.core.refund_request_csrf import create_csrf_cookie_value, verify_csrf_token
from app.core.sale_reference import SALE_REFERENCE_PATTERN
from app.models.sale import Sale
from app.schemas.feedback import FeedbackMessageType

FORM_TTL = 900
SELECTION_TTL = 1800
RECOVERY_RESULTS = {
    "prepared": "Access prepared. The old token is invalid. Send the recovery email separately.",
    "already_prepared": "This request already prepared access.",
    "accepted": "Resend accepted the recovery email. Mailbox delivery is unconfirmed.",
    "disabled": "Recovery email delivery is disabled.",
    "download_unavailable": "The download entitlement is unavailable. Review access before sending.",
    "failed": "Recovery email failed. Check the recorded outcome before retrying.",
    "sending": "A recovery email attempt is in progress.",
    "ambiguous": "Recovery email acceptance is uncertain. Follow the existing Resend reconciliation procedure.",
    "reconciliation_required": "Recovery email requires reconciliation before further action.",
    "stale_attempt": "This email attempt is stale. Review the current recovery record.",
}


@dataclass(frozen=True)
class FeedbackFilters:
    status: str
    category: FeedbackMessageType | None
    search: str
    page: int

    def params(self) -> dict[str, str | int]:
        params: dict[str, str | int] = {}
        if self.status != "open":
            params["status"] = self.status
        if self.category:
            params["category"] = self.category.value
        if self.search:
            params["q"] = self.search
        if self.page != 1:
            params["page"] = self.page
        return params

    def url(self, path: str = "/admin/feedback", **updates: str | int) -> str:
        params = self.params() | updates
        return (
            f"{path}?{urlencode(params, quote_via=quote, safe=':')}" if params else path
        )


def feedback_filters(
    status: Literal["open", "resolved", "all"] = Query(default="open"),
    category: FeedbackMessageType | Literal[""] = Query(default=""),
    q: str = Query(default="", max_length=200),
    page: int = Query(default=1, ge=1, le=40_000_000),
) -> FeedbackFilters:
    return FeedbackFilters(status, category or None, q.strip(), page)


@dataclass(frozen=True)
class FeedbackForm:
    id: str
    token: str

    def set_cookie(
        self, response: Response, request: Request, path: str, *, context: str
    ) -> None:
        _set_cookie(
            response,
            request,
            f"feedback_form_{self.id}",
            create_csrf_cookie_value(self.id, self.token, context=context),
            path=path,
            max_age=FORM_TTL,
        )


def new_feedback_form() -> FeedbackForm | None:
    if not settings.SECRET_KEY.strip():
        return None
    return FeedbackForm(token_hex(16), token_hex(32))


def require_feedback_form(
    request: Request, cookie_id: str, token: str, *, context: str
) -> None:
    if not settings.SECRET_KEY.strip() or not verify_csrf_token(
        cookie_id,
        token,
        request.cookies.get(f"feedback_form_{cookie_id}"),
        context=context,
    ):
        raise HTTPException(403, "Invalid Feedback form. Reload the workspace.")


def _set_cookie(
    response: Response,
    request: Request,
    name: str,
    value: str,
    *,
    path: str,
    max_age: int,
) -> None:
    response.set_cookie(
        name,
        value,
        path=path,
        max_age=max_age,
        httponly=True,
        samesite="strict",
        secure=settings.APP_ENV == "prod" or request.url.scheme == "https",
    )


def purchase_identity(sale: Sale) -> str:
    payload = json.dumps(
        [
            sale.id,
            sale.sale_reference,
            sale.customer_email,
            sale.purchase_language,
            sale.payment_provider,
            sale.external_payment_id,
        ]
    )
    return sha256(payload.encode()).hexdigest()


@dataclass(frozen=True)
class ConfirmedPurchase:
    reference: str
    timestamp: int
    proof: str

    @classmethod
    def from_request(
        cls, request: Request, feedback_id: int
    ) -> "ConfirmedPurchase | None":
        value = request.cookies.get(f"feedback_purchase_{feedback_id}", "")
        fields = value.split(".", 2)
        if len(fields) != 3:
            return None
        reference, timestamp, proof = fields
        if (
            not SALE_REFERENCE_PATTERN.fullmatch(reference)
            or len(timestamp) != 10
            or not timestamp.isascii()
            or not timestamp.isdecimal()
        ):
            return None
        issued = int(timestamp)
        if not 0 <= int(time()) - issued < SELECTION_TTL:
            return None
        return cls(reference, issued, proof)

    def matches(self, feedback_id: int, sale: Sale) -> bool:
        if self.reference != sale.sale_reference or not settings.SECRET_KEY.strip():
            return False
        return verify_csrf_token(
            f"{self.timestamp:032x}",
            self.proof.split(".", 1)[0],
            self.proof,
            context=f"feedback-purchase:v1:{feedback_id}:{purchase_identity(sale)}",
        )


def set_confirmed_purchase(
    response: Response, request: Request, feedback_id: int, sale: Sale
) -> None:
    timestamp = int(time())
    proof = create_csrf_cookie_value(
        f"{timestamp:032x}",
        token_hex(32),
        context=f"feedback-purchase:v1:{feedback_id}:{purchase_identity(sale)}",
    )
    _set_cookie(
        response,
        request,
        f"feedback_purchase_{feedback_id}",
        f"{sale.sale_reference}.{timestamp}.{proof}",
        path=f"/admin/feedback/{feedback_id}",
        max_age=SELECTION_TTL,
    )
