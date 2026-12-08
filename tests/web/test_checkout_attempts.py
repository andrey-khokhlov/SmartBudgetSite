from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import Mock

import pytest
from sqlalchemy.exc import SQLAlchemyError

from app.core.checkout_attempts import CheckoutAttempts
from app.dependencies import get_db
from app.main import app
from app.models.enums import PaymentStatus
from app.models.sale import Sale
from app.services.lava_top.client import LavaTopInvoice, LavaTopRequestError
from tests.web.test_checkout_initiation import (
    checkout_attempt_from,
    create_checkout_catalog,
    open_checkout_attempt,
)
from tests.web.test_public_consultations import seed_consultations


@pytest.fixture(params=["product", "consultation"])
def checkout(request, db_session):
    data = {"customer_email": "buyer@example.com", "currency": "EUR"}
    if request.param == "product":
        product = create_checkout_catalog(db_session, slug="smartbudget-int-standard")
        return f"/checkout/{product.slug}", data | {"consultation": "0"}
    offer_id = seed_consultations(db_session)["EUR"]
    return f"/consultations/checkout/{offer_id}", data


def test_concurrent_submission_and_replay_only_create_one_invoice(
    client, db_session, checkout, monkeypatch
):
    path, data = checkout
    provider_entered = Event()
    provider_can_return = Event()
    pay_url = "https://pay.example/hosted"

    def create_invoice(**kwargs):
        provider_entered.set()
        assert provider_can_return.wait(timeout=10)
        return LavaTopInvoice(f"invoice-{provider.call_count}", pay_url)

    provider = Mock(side_effect=create_invoice)
    monkeypatch.setattr("app.services.payment_service.create_invoice", provider)
    page = client.get(path, params={"currency": "EUR"})
    assert page.headers["cache-control"] == "no-store"
    token = checkout_attempt_from(page)

    def submit(attempt):
        return client.post(
            path, data=data | {"checkout_attempt": attempt}, follow_redirects=False
        )

    with ThreadPoolExecutor(max_workers=1) as pool:
        original = pool.submit(submit, token)
        try:
            assert provider_entered.wait(timeout=10)
            duplicate = submit(token)
            assert duplicate.status_code == 409
            assert "first submission may still be processing" in duplicate.text
            provider.assert_called_once()
        finally:
            provider_can_return.set()
        assert original.result(timeout=10).headers["location"] == pay_url

    replay = submit(token)
    assert replay.status_code == 409
    assert replay.headers["cache-control"] == "no-store"
    assert "location" not in replay.headers
    assert pay_url not in replay.text
    assert token not in replay.text
    provider.assert_called_once()
    assert db_session.query(Sale).count() == 1

    new_token = checkout_attempt_from(client.get(replay.context["checkout_reopen_url"]))
    assert new_token != token
    assert submit(new_token).status_code == 303
    assert provider.call_count == 2
    assert db_session.query(Sale).count() == 2


def test_missing_invalid_expired_and_other_path_attempts_fail_closed(
    client, checkout, monkeypatch
):
    path, data = checkout
    now = 100.0
    attempts = CheckoutAttempts(ttl_seconds=20, clock=lambda: now)
    monkeypatch.setattr(app.state, "checkout_attempts", attempts)
    provider = Mock()
    monkeypatch.setattr("app.services.payment_service.create_invoice", provider)

    expired = open_checkout_attempt(client, path)
    now += 20
    fresh = open_checkout_attempt(client, path)
    tampered = fresh[:-1] + ("b" if fresh.endswith("a") else "a")
    other_path = attempts.issue("/checkout/other-product")
    for token in (None, "malformed", tampered, other_path, expired):
        payload = data if token is None else data | {"checkout_attempt": token}
        response = client.post(f"{path}?lang=ru", data=payload)
        assert response.status_code == 400
        assert "Эта форма оплаты больше не действует" in response.text
    provider.assert_not_called()


def test_capacity_retains_unexpired_claims_and_restart_rejects_old_forms(
    client, checkout, monkeypatch
):
    path, data = checkout
    now = 100.0
    monkeypatch.setattr(
        app.state,
        "checkout_attempts",
        CheckoutAttempts(capacity=1, ttl_seconds=20, clock=lambda: now),
    )
    provider = Mock(
        side_effect=[
            LavaTopInvoice("first", "https://pay.example/first"),
            LavaTopInvoice("second", "https://pay.example/second"),
        ]
    )
    monkeypatch.setattr("app.services.payment_service.create_invoice", provider)

    def submit(attempt):
        return client.post(
            path, data=data | {"checkout_attempt": attempt}, follow_redirects=False
        )

    first = open_checkout_attempt(client, path)
    assert submit(first).status_code == 303
    now += 10
    second = open_checkout_attempt(client, path)
    assert submit(second).status_code == 503
    assert submit(first).status_code == 409
    provider.assert_called_once()
    now += 10
    assert submit(second).status_code == 303
    assert provider.call_count == 2

    fresh = open_checkout_attempt(client, path)
    monkeypatch.setattr(app.state, "checkout_attempts", CheckoutAttempts())
    assert submit(fresh).status_code == 400
    assert submit(second).status_code == 400
    assert provider.call_count == 2


@pytest.mark.parametrize("failure", ["provider", "invoice_commit"])
def test_failed_attempt_cannot_replay_invoice_creation(
    client, db_session, checkout, monkeypatch, caplog, failure
):
    path, data = checkout
    provider = Mock(
        return_value=LavaTopInvoice("private-id", "https://pay.example/private")
    )
    monkeypatch.setattr("app.services.payment_service.create_invoice", provider)
    if failure == "provider":
        provider.side_effect = LavaTopRequestError("private provider error")
    else:

        def db_with_failed_commit():
            yield db_session

        monkeypatch.setitem(app.dependency_overrides, get_db, db_with_failed_commit)
        monkeypatch.setattr(
            db_session, "commit", Mock(side_effect=SQLAlchemyError("private error"))
        )

    token = open_checkout_attempt(client, path)
    payload = data | {"checkout_attempt": token}
    response = client.post(path, data=payload, follow_redirects=False)
    assert response.status_code == 503
    assert "contact support before starting another checkout" in response.text
    assert "Open a new checkout form" in response.text
    assert "location" not in response.headers
    assert "private" not in response.text
    assert client.post(path, data=payload).status_code == 409
    provider.assert_called_once()

    if failure == "provider":
        sale = db_session.query(Sale).one()
        assert sale.payment_status == PaymentStatus.FAILED
        assert sale.external_payment_id is None
    else:
        assert "provider_invoice_id=private-id" in caplog.text
        assert db_session.query(Sale).count() == 0
