from contextlib import contextmanager
from decimal import Decimal
from unittest.mock import Mock

import pytest
from sqlalchemy import event
from sqlalchemy.orm import Session

from app.core.config import PAYMENT_RESULT_PATH, settings
from app.models.consultation_entitlement import ConsultationEntitlement
from app.models.download_entitlement import DownloadEntitlement
from app.models.purchase_email_delivery import PurchaseEmailDelivery
from app.models.sale import Sale
from app.models.sale_item import SaleItem
from app.services.sale_service import create_standalone_service_sale
from tests.api.test_lava_top_payment_webhook import WEBHOOK_URL, create_sale, payload
from tests.services.test_standalone_consultation_payment import add_offer

INVOICE_ID = "3fa85f64-5717-4562-b3fc-2c963f66afa6"
UNKNOWN_COPY = {
    "en": ("Purchase information", "Once your payment is confirmed, purchase access instructions will be sent to the email address provided during checkout."),
    "ru": ("Информация о покупке", "После подтверждения оплаты инструкции по получению покупки будут отправлены на электронную почту, указанную при оплате."),
}
PAID_COPY = {
    "en": ("Purchase access instructions will be sent to the email address provided during checkout.", "Purchase access instructions have been sent to the email address provided during checkout."),
    "ru": ("Инструкции по получению покупки будут отправлены на электронную почту, указанную при оплате.", "Инструкции по получению покупки отправлены на электронную почту, указанную при оплате."),
}


@contextmanager
def observe_result_reads(monkeypatch):
    statements = []

    def record(execution):
        statements.append(str(execution.statement))

    with monkeypatch.context() as patches:
        for target in (
            "httpx.post",
            "httpx.get",
            "app.services.payment_reconciliation_service.reconcile_payment_event",
            "app.services.purchase_email_delivery_service.deliver_purchase_email_after_payment_commit",
            "app.services.mail_service.send_email",
        ):
            patches.setattr(target, Mock(side_effect=AssertionError(target)))
        for method in ("flush", "commit"):
            patches.setattr(Session, method, Mock(side_effect=AssertionError(method)))

        event.listen(Session, "do_orm_execute", record)
        try:
            yield statements
        finally:
            event.remove(Session, "do_orm_execute", record)


def add_sale(db, *, status="pending", provider="lava_top"):
    db.add(
        Sale(
            customer_email="private-buyer@example.test",
            amount=Decimal("917.31"),
            currency="EUR",
            payment_provider=provider,
            payment_status=status,
            external_payment_id=INVOICE_ID,
        )
    )
    db.commit()


def assert_private_result(response, *, status=200):
    assert response.status_code == status
    assert response.headers["cache-control"] == "no-store"
    assert response.headers["referrer-policy"] == "no-referrer"
    assert INVOICE_ID not in response.text
    assert "invoiceId" not in response.text
    assert "private-buyer@" not in response.text
    assert "917.31" not in response.text


def assert_personal_header(response, lang):
    name = "Андрей Хохлов" if lang == "ru" else "Andrey Khokhlov"
    assert f'<span class="brand">{name}</span>' in response.text


@pytest.mark.parametrize(
    ("status", "browser_hint", "en", "ru"),
    [
        ("paid", "cancelled", "Payment confirmed", "Оплата подтверждена"),
        ("pending", "cancelled", "Payment is being verified", "Платёж проверяется"),
        ("failed", "success", "Payment unsuccessful", "Оплата не завершена"),
        ("refunded", "success", "Payment refunded", "Оплата возвращена"),
    ],
)
@pytest.mark.parametrize("lang", ["en", "ru"])
def test_result_displays_only_authoritative_state(
    client, db_session, monkeypatch, status, browser_hint, en, ru, lang
):
    add_sale(db_session, status=status)

    with observe_result_reads(monkeypatch) as statements:
        response = client.get(
            PAYMENT_RESULT_PATH,
            params={"invoiceId": INVOICE_ID, "status": browser_hint, "lang": lang},
        )

    assert_private_result(response)
    assert_personal_header(response, lang)
    title = en if lang == "en" else ru
    other_lang = "en" if lang == "ru" else "ru"
    assert f'<h1 class="checkout-title">{title}</h1>' in response.text
    assert f'payment-result-icon--{status}"' in response.text
    assert 'aria-hidden="true" focusable="false"' in response.text
    assert f'<html lang="{lang}">' in response.text
    assert f'href="?lang={other_lang}"' in response.text
    assert f"status={browser_hint}" not in response.text
    if status == "paid":
        assert PAID_COPY[lang][0] in response.text
    (statement,) = statements
    assert statement.splitlines()[0].strip() == "SELECT sales.payment_status, purchase_email_deliveries.status AS email_status"
    assert "LEFT OUTER JOIN purchase_email_deliveries" in statement
    assert "sales.payment_provider =" in statement
    assert "sales.external_payment_id =" in statement
    assert "FOR UPDATE" not in statement.upper()
    assert db_session.query(Sale).one().payment_status == status


@pytest.mark.parametrize("lang", ["ru", "en"])
@pytest.mark.parametrize("email_status", ["sent", "pending", "failed", None])
def test_paid_email_copy_uses_durable_delivery_status(client, db_session, monkeypatch, lang, email_status):
    add_sale(db_session, status="paid")
    if email_status is not None:
        sale_id = db_session.query(Sale).one().id
        db_session.add(PurchaseEmailDelivery(sale_id=sale_id, status=email_status))
        db_session.commit()
    with observe_result_reads(monkeypatch) as statements:
        response = client.get(PAYMENT_RESULT_PATH, params={"invoiceId": INVOICE_ID, "lang": lang})
    assert_private_result(response)
    assert len(statements) == 1
    prospective, sent = PAID_COPY[lang]
    expected, excluded = (sent, prospective) if email_status == "sent" else (prospective, sent)
    assert expected in response.text and excluded not in response.text


@pytest.mark.parametrize(
    "ids",
    [
        [],
        [""],
        ["../invalid"],
        ["a" * 512],
        [f" {INVOICE_ID}"],
        [INVOICE_ID, INVOICE_ID],
    ],
)
@pytest.mark.parametrize("lang", ["en", "ru"])
def test_missing_invalid_or_ambiguous_id_skips_lookup(
    client, db_session, monkeypatch, ids, lang
):
    add_sale(db_session, status="paid")
    params = [("invoiceId", value) for value in ids]
    params.extend([("status", "browser-status-secret"), ("lang", lang)])

    with observe_result_reads(monkeypatch) as statements:
        response = client.get(PAYMENT_RESULT_PATH, params=params)

    assert_private_result(response)
    assert_personal_header(response, lang)
    title, message = UNKNOWN_COPY[lang]
    assert f'<h1 class="checkout-title">{title}</h1>' in response.text
    assert f"<p>{message}</p>" in response.text
    assert 'payment-result-icon--unknown"' in response.text
    assert "browser-status-secret" not in response.text
    result_card = response.text.split('class="checkout-card payment-result"', 1)[1].split("</section>", 1)[0]
    assert "<a " not in result_card and result_card.count("<p>") == 1
    assert not statements


def test_result_requires_an_exact_lava_top_identity(client, db_session):
    add_sale(db_session, status="paid", provider="manual")
    params = {"invoiceId": INVOICE_ID, "lang": "ru"}
    response = client.get(PAYMENT_RESULT_PATH, params=params)
    assert_private_result(response)
    assert_personal_header(response, "ru")
    assert UNKNOWN_COPY["ru"][0] in response.text

    add_sale(db_session, status="pending")
    response = client.get(PAYMENT_RESULT_PATH, params=params)
    assert_private_result(response)
    assert "Платёж проверяется" in response.text

    params["invoiceId"] = INVOICE_ID.upper()
    response = client.get(PAYMENT_RESULT_PATH, params=params)
    assert_private_result(response)
    assert UNKNOWN_COPY["ru"][0] in response.text


@pytest.mark.parametrize("lang", ["ru", "en"])
def test_unmatched_valid_invoice_returns_neutral_information(client, monkeypatch, lang):
    with observe_result_reads(monkeypatch) as statements:
        response = client.get(PAYMENT_RESULT_PATH, params={"invoiceId": INVOICE_ID, "status": "success", "lang": lang})
    assert_private_result(response)
    assert len(statements) == 1
    title, message = UNKNOWN_COPY[lang]
    assert f'<h1 class="checkout-title">{title}</h1>' in response.text
    assert f"<p>{message}</p>" in response.text
    assert 'payment-result-icon--unknown"' in response.text


@pytest.mark.parametrize("lang", ["ru", "en"])
@pytest.mark.parametrize("purchase_type", ["product", "consultation"])
def test_recognized_purchase_keeps_personal_header(
    client, db_session, lang, purchase_type
):
    if purchase_type == "product":
        sale = create_sale(db_session)
        sale.external_payment_id = INVOICE_ID
    else:
        create_standalone_service_sale(
            db_session,
            service_addon_id=add_offer(db_session, "EUR"),
            service_name="Initial setup consultation",
            customer_email="private-buyer@example.test",
            amount=Decimal("101.25"),
            currency="EUR",
            payment_provider="lava_top",
            external_payment_id=INVOICE_ID,
        )
    db_session.commit()

    response = client.get(
        PAYMENT_RESULT_PATH, params={"invoiceId": INVOICE_ID, "lang": lang}
    )
    assert_private_result(response)
    assert response.context["result_state"] == "pending"
    assert_personal_header(response, lang)


def test_return_and_refresh_leave_fulfillment_to_authenticated_webhook(
    client, db_session, monkeypatch
):
    sale = create_sale(db_session)
    sale.external_payment_id = INVOICE_ID
    db_session.commit()
    monkeypatch.setattr(settings, "LAVA_TOP_WEBHOOK_SECRET", "browser-return-test-key")
    monkeypatch.setattr(settings, "PURCHASE_EMAIL_DELIVERY_ENABLED", False)
    params = {"invoiceId": INVOICE_ID, "status": "success"}

    with observe_result_reads(monkeypatch) as statements:
        before = client.get(PAYMENT_RESULT_PATH, params=params)
    assert_private_result(before)
    assert "Payment is being verified" in before.text
    assert len(statements) == 1
    assert db_session.query(Sale).one().payment_status == "pending"
    assert db_session.query(SaleItem).count() == 1
    assert db_session.query(DownloadEntitlement).count() == 0
    assert db_session.query(ConsultationEntitlement).count() == 0
    assert db_session.query(PurchaseEmailDelivery).count() == 0

    webhook = client.post(
        WEBHOOK_URL,
        headers={"X-Api-Key": "browser-return-test-key"},
        json=payload(invoice_id=INVOICE_ID),
    )
    assert webhook.status_code == 204
    token = db_session.query(DownloadEntitlement).one().download_token

    with observe_result_reads(monkeypatch) as statements:
        for _ in range(2):
            after = client.get(PAYMENT_RESULT_PATH, params=params)
            assert_private_result(after)
            assert "Payment confirmed" in after.text
            assert token not in after.text
            assert "SmartBudget.zip" not in after.text

    assert len(statements) == 2
    db_session.expire_all()
    assert db_session.query(Sale).one().payment_status == "paid"
    assert db_session.query(SaleItem).count() == 1
    assert db_session.query(DownloadEntitlement).one().download_token == token
    assert db_session.query(ConsultationEntitlement).count() == 0
    assert db_session.query(PurchaseEmailDelivery).count() == 1


def test_result_method_error_keeps_privacy_headers(client):
    assert_private_result(client.post(PAYMENT_RESULT_PATH), status=405)
