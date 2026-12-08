from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest

from app.core.config import settings
from app.models.enums import PaymentCheckResult, PaymentStatus
from app.models.lava_top_batch_recovery import LavaTopBatchEvidence
from app.models.lava_top_payment_recovery import LavaTopPaymentRecovery
from app.models.sale import Sale
from app.models.sale_item import SaleItem
from tests.services.test_standalone_consultation_payment import add_offer

NOW = datetime.now(UTC)


def add_sale(db, status, *, age=1, **fields):
    sale = Sale(
        customer_email="operator-test@example.com",
        amount=Decimal("50.00"),
        currency="RUB",
        payment_provider="lava_top",
        payment_status=status,
        created_at=NOW - timedelta(hours=age),
        **({"external_payment_id": str(uuid4())} | fields),
    )
    db.add(sale)
    db.commit()
    return sale


def ids(response):
    return [sale.id for sale, _ in response.context["sales"]]


def row(response, sale):
    return response.text.split(f'<td class="sales-col-id">{sale.id}</td>', 1)[1].split(
        "</tr>", 1
    )[0]


def test_admin_defaults_to_commercial_sales_and_offers_explicit_filters(
    auth_client, db_session
):
    old = add_sale(db_session, PaymentStatus.PENDING, age=25)
    recent = add_sale(db_session, PaymentStatus.PENDING, external_payment_id=None)
    paid = add_sale(db_session, PaymentStatus.PAID)
    failed = add_sale(db_session, PaymentStatus.FAILED)
    refunded = add_sale(db_session, PaymentStatus.REFUNDED)

    assert ids(auth_client.get("/admin/sales")) == [refunded.id, paid.id]
    for status, expected in (
        ("pending", [recent.id, old.id]),
        ("failed", [failed.id]),
        ("paid", [paid.id]),
        ("refunded", [refunded.id]),
        ("all", [refunded.id, failed.id, paid.id, recent.id, old.id]),
        ("", [refunded.id, failed.id, paid.id, recent.id, old.id]),
    ):
        page = auth_client.get("/admin/sales", params={"status": status})
        assert ids(page) == expected
    assert "Awaiting payment" in row(page, recent)
    assert "No confirmed payment" in row(page, old)
    assert "sales-payment-note--attention" not in page.text
    assert "data-external-payment-id=" not in row(page, recent)
    assert f'data-external-payment-id="{paid.external_payment_id}"' in row(page, paid)


@pytest.mark.parametrize("mode", ["disabled", "validate", "active"])
def test_pending_notes_and_attention_use_sale_evidence(
    auth_client, db_session, monkeypatch, mode
):
    monkeypatch.setattr(settings, "LAVA_TOP_BATCH_MODE", mode)
    manual = add_sale(
        db_session,
        PaymentStatus.PENDING,
        payment_last_checked_at=NOW,
        payment_last_check_result=PaymentCheckResult.NON_TERMINAL,
    )
    auto, parked, ordinary = [
        add_sale(db_session, PaymentStatus.PENDING, age=48) for _ in range(3)
    ]
    conflict = add_sale(db_session, PaymentStatus.REFUNDED)
    for target, outcome in (
        (auto, "non_terminal"),
        (parked, "review_provider_failed"),
        (ordinary, "rate_limited"),
    ):
        db_session.add(
            LavaTopPaymentRecovery(
                sale_id=target.id, last_checked_at=NOW, last_outcome=outcome
            )
        )
    for target, invoice_id, condition, reviewed in (
        (conflict, conflict.external_payment_id, "payment_evidence_conflict", None),
        (ordinary, str(uuid4()), "payment_evidence_conflict", None),
        (ordinary, ordinary.external_payment_id, "payment_evidence_conflict", NOW),
        (None, auto.external_payment_id, "unknown_ownership", None),
    ):
        db_session.add(
            LavaTopBatchEvidence(
                sale_id=target.id if target else None,
                invoice_id=invoice_id,
                condition=condition,
                executed_at=NOW,
                amount=50,
                currency="RUB",
                first_observed_at=NOW,
                last_observed_at=NOW,
                reviewed_at=reviewed,
            )
        )
    db_session.commit()
    response = auth_client.get("/admin/sales?status=all")
    for observed in (manual, auto):
        assert "Provider reported payment pending" in row(response, observed)
    assert "No confirmed payment" in row(response, ordinary)
    for needs_review in (parked, conflict):
        assert "Review payment evidence" in row(response, needs_review)
    assert set(ids(auth_client.get("/admin/sales?status=attention"))) == {
        parked.id,
        conflict.id,
    }


def test_combined_filters_apply_before_page_limit(auth_client, db_session):
    target = add_sale(db_session, PaymentStatus.REFUNDED, age=48)
    offer_id = add_offer(db_session)
    for _ in range(2):
        db_session.add(
            SaleItem(
                sale_id=target.id,
                item_type="service",
                service_addon_id=offer_id,
                item_name="Consultation",
                amount=Decimal("25"),
                currency_code="RUB",
                quantity=1,
            )
        )
    for _ in range(51):
        db_session.add(
            Sale(
                customer_email="other@example.test",
                amount=50,
                currency="RUB",
                payment_status=PaymentStatus.PAID,
            )
        )
    db_session.commit()
    page = auth_client.get(
        "/admin/sales",
        params={"customer_email": "OPERATOR-TEST", "item_type": "service"},
    )
    assert ids(page) == [target.id]
    assert page.context["has_next"] is False
    second = auth_client.get("/admin/sales?status=all&page=2")
    assert len(ids(second)) == 2 and ids(second)[-1] == target.id
