from datetime import UTC, datetime, timedelta
from decimal import Decimal
from unittest.mock import Mock

import pytest

from app.core.config import settings
from app.models.feedback import FeedbackMessage
from app.models.product_release import ProductRelease
from app.models.purchase_access_recovery import PurchaseAccessRecovery
from app.models.refund_operation import RefundOperation
from app.models.sale import Sale
from app.services.email_transport import (
    EmailTransportAmbiguousError,
    EmailTransportDefinitiveError,
    EmailTransportResult,
)
from app.services.purchase_access_recovery_service import VERIFY_CONFIRMATION
from tests.services.test_purchase_access_recovery import create_paid_recovery_sale
from tests.services.test_purchase_email_delivery_service import configure_email


def add_feedback(db, **values):
    fields = {
        "type": "download_issue",
        "email": "contact@example.com",
        "subject": "Access request",
        "message": "Please check why I cannot download my product.",
        "is_resolved": False,
        "is_published": False,
    }
    item = FeedbackMessage(**(fields | values))
    db.add(item)
    db.commit()
    return item.id


def paid_sale(db, **kwargs):
    sale_id = create_paid_recovery_sale(db, **kwargs)
    sale = db.get(Sale, sale_id)
    sale.customer_email = "buyer@example.com"
    db.commit()
    return sale


@pytest.fixture
def admin_csrf(monkeypatch):
    monkeypatch.setattr(settings, "SECRET_KEY", "isolated-feedback-workspace-test")
    monkeypatch.setattr(settings, "PURCHASE_EMAIL_DELIVERY_ENABLED", False)


def csrf_data(response):
    form = response.context["form"]
    return {"csrf_id": form.id, "csrf_token": form.token}


def confirm_data(response, sale):
    return csrf_data(response) | {
        "purchase_reference": sale.sale_reference,
        "purchase_email": response.context["purchase_email"],
    }


def recovery_data(response):
    return csrf_data(response) | {"identity": response.context["purchase_identity"]}


def prepare_data(response, **overrides):
    data = recovery_data(response) | {
        "verification": VERIFY_CONFIRMATION,
        "verification_method": "provider_dashboard",
        "reason": "Verified original payment in the provider dashboard.",
        "invalidate_previous": "yes",
        "expected_recovery_id": 0,
    }
    return data | overrides


def test_overview_counts_order_filters_search_and_return_context(
    auth_client, db_session
):
    now = datetime.now(UTC)
    first = add_feedback(
        db_session,
        subject="Paid yesterday",
        support_reference="PAY-ABCDEFGHJKMNPQ",
        created_at=now,
    )
    second = add_feedback(
        db_session,
        subject="Download % issue",
        support_reference="DL-ABCDEFGH",
        created_at=now,
        reply_sent_at=now,
    )
    closed = add_feedback(
        db_session,
        subject="Closed question",
        type="general_question",
        email="other@example.com",
        is_resolved=True,
        created_at=now + timedelta(seconds=1),
    )

    page = auth_client.get("/admin/feedback")
    assert [item.id for item in page.context["items"]] == [second, first]
    assert page.context["counts"] == {False: 2, True: 1}
    assert '<dd id="feedback-count-total">3</dd>' in page.text
    assert "Sent" in page.text and "Unsent" in page.text
    assert "private, no-store" == page.headers["cache-control"]

    for params, expected in (
        ({"status": "resolved"}, [closed]),
        ({"status": "all"}, [second, first, closed]),
        ({"status": "all", "category": "general_question"}, [closed]),
        ({"status": "all", "q": "other@EXAMPLE"}, [closed]),
        ({"q": f"#{first}"}, [first]),
        ({"q": "PAID YESTERDAY"}, [first]),
        ({"q": "pay-abcdefghjkmnpq"}, [first]),
        ({"q": "dl-abcdefgh"}, [second]),
        ({"q": "%"}, [second]),
        ({"q": "does not exist"}, []),
    ):
        result = auth_client.get("/admin/feedback", params=params)
        assert [item.id for item in result.context["items"]] == expected

    detail = auth_client.get(
        f"/admin/feedback/{closed}?status=resolved&category=general_question&q=Closed&page=2"
    )
    assert (
        "/admin/feedback?status=resolved&amp;category=general_question&amp;q=Closed&amp;page=2"
        in detail.text
    )
    assert "Purchase &amp; Payment" not in detail.text
    assert "Download Access" not in detail.text
    assert "Customer Communication" in detail.text
    for action, data in (("reply", {"admin_reply": "Saved response"}), ("resolve", {})):
        response = auth_client.post(
            f"/admin/feedback/{closed}/{action}?status=resolved&category=general_question&q=Closed&page=2",
            data=data,
            follow_redirects=False,
        )
        assert response.status_code == 303
        assert (
            "status=resolved&category=general_question&q=Closed&page=2"
            in response.headers["location"]
        )
    db_session.expire_all()
    assert not db_session.get(FeedbackMessage, closed).is_resolved


def test_overview_paginates_filtered_rows_with_stable_order(auth_client, db_session):
    stamp = datetime.now(UTC)
    rows = [
        FeedbackMessage(
            type="purchase_issue",
            subject=f"Receipt {i}",
            email="key@example.com",
            message="Purchase not confirmed",
            is_resolved=False,
            is_published=False,
            created_at=stamp,
        )
        for i in range(52)
    ]
    db_session.add_all(rows)
    db_session.commit()
    ids = [row.id for row in rows]
    path = "/admin/feedback?category=purchase_issue&q=Receipt"
    first = auth_client.get(path)
    second = auth_client.get(path + "&page=2")
    assert [item.id for item in first.context["items"]] == list(reversed(ids[2:]))
    assert [item.id for item in second.context["items"]] == list(reversed(ids[:2]))
    assert first.context["has_next"] and not second.context["has_next"]
    assert (
        f"/admin/feedback/{ids[0]}?category=purchase_issue&amp;q=Receipt&amp;page=2"
        in second.text
    )


@pytest.mark.parametrize("reference_type", ["PAY", "DL"])
def test_exact_support_references_show_authoritative_context(
    auth_client, db_session, admin_csrf, reference_type, caplog
):
    sale = paid_sale(db_session)
    grant = sale.items[0].download_entitlement
    reference = (
        sale.sale_reference if reference_type == "PAY" else grant.support_reference
    )
    token, storage_key = grant.download_token, grant.release.storage_key
    item_id = add_feedback(
        db_session, support_reference=reference, name="Support customer"
    )

    page = auth_client.get(f"/admin/feedback/{item_id}")
    assert page.status_code == 200
    assert page.context["purchase"].sale.id == sale.id
    assert page.context["purchase"].emails_differ
    for text in (
        "Contact email",
        "contact@example.com",
        sale.customer_email,
        "Local payment status",
        "Support customer",
        "differs from",
        "Investigate the reported issue",
        "Prepare Access Recovery",
        "invalidates the previous token",
        "Payment provider",
    ):
        assert text in page.text
    assert sale.external_payment_id in page.text
    assert "Confirm purchase" not in page.text
    for value in (token, storage_key):
        assert value not in page.text and value not in caplog.text
    assert "corrected_email" not in page.text


def test_email_candidates_need_explicit_confirmation_across_payment_states(
    auth_client, db_session, admin_csrf
):
    sales = [
        Sale(
            customer_email="buyer@example.com",
            currency="EUR",
            amount=Decimal("10"),
            payment_status=state,
        )
        for state in ("pending", "paid", "failed", "refunded")
    ]
    outsider = Sale(
        customer_email="other@example.com", currency="EUR", amount=Decimal("9")
    )
    db_session.add_all([*sales, outsider])
    db_session.commit()
    item_id = add_feedback(db_session, support_reference="PAY-ABCDEFGHJKMNPQ")
    path = f"/admin/feedback/{item_id}"
    assert "No purchase matched the stored reference" in auth_client.get(path).text
    page = auth_client.get(path, params={"purchase_email": "Buyer@Example.COM"})
    assert page.context["purchase"] is None
    assert {row.payment_status for row in page.context["candidates"]} == {
        "pending",
        "paid",
        "failed",
        "refunded",
    }
    assert "Select the correct purchase and confirm it." in page.text
    assert "Prepare Access Recovery" not in page.text
    assert (
        auth_client.post(
            path + "/purchase/confirm", data=confirm_data(page, outsider)
        ).status_code
        == 409
    )
    assert (
        auth_client.post(
            path + "/purchase/confirm",
            data=confirm_data(page, outsider)
            | {"purchase_email": outsider.customer_email},
        ).status_code
        == 403
    )
    assert (
        auth_client.post(
            path + "/purchase/confirm",
            data=confirm_data(page, sales[0]) | {"csrf_token": "0" * 64},
        ).status_code
        == 403
    )

    confirmed = auth_client.post(
        path + "/purchase/confirm", data=confirm_data(page, sales[0])
    )
    assert confirmed.status_code == 200
    assert confirmed.context["purchase"].sale.id == sales[0].id
    assert "existing payment reconciliation" in confirmed.text
    assert "Prepare Access Recovery" not in confirmed.text
    assert "HttpOnly" in confirmed.history[0].headers["set-cookie"]
    db_session.expire_all()
    assert db_session.get(FeedbackMessage, item_id).email == "contact@example.com"
    assert (
        db_session.get(FeedbackMessage, item_id).support_reference
        == "PAY-ABCDEFGHJKMNPQ"
    )


@pytest.mark.parametrize(
    ("case", "guidance", "can_prepare"),
    [
        ("pending", "existing payment reconciliation", False),
        ("failed", "Review the failed payment", False),
        ("refunded", "Review the refund in Sale Detail", False),
        ("refund_pending", "Review the existing refund operation", False),
        ("expired", "Expired", True),
        ("exhausted", "Attempts exhausted", True),
        ("mismatched", "G13D incident investigation", False),
        ("missing", "Entitlement missing", False),
        ("consultation", "Review consultation Sales manually", False),
        ("bundle", "Review consultation Sales manually", False),
        ("unverified_provider", "no verifiable payment-provider identity", False),
    ],
)
def test_authoritative_diagnostics(
    auth_client, db_session, admin_csrf, case, guidance, can_prepare
):
    sale = paid_sale(
        db_session, kind=case if case in {"consultation", "bundle"} else "product"
    )
    grant = next(
        (item.download_entitlement for item in sale.items if item.download_entitlement),
        None,
    )
    if case in {"pending", "failed", "refunded"}:
        sale.payment_status = case
    elif case == "refund_pending":
        db_session.add(
            RefundOperation(
                sale_id=sale.id,
                amount=sale.amount,
                currency=sale.currency,
                payment_provider=sale.payment_provider,
                external_payment_id=sale.external_payment_id,
            )
        )
    elif case == "expired":
        grant.expires_at = datetime.now(UTC) - timedelta(minutes=5)
    elif case == "exhausted":
        grant.attempt_count = settings.DOWNLOAD_MAX_ATTEMPTS
    elif case == "mismatched":
        release = ProductRelease(
            product_id=grant.release.product_id,
            version="9.0",
            storage_provider="cloudflare_r2",
            storage_key="private/not-purchased.zip",
            original_filename="fake.zip",
            is_active=False,
        )
        db_session.add(release)
        db_session.flush()
        grant.release_id = release.id
    elif case == "missing":
        db_session.delete(grant)
    elif case == "unverified_provider":
        sale.external_payment_id = None
    reference = sale.sale_reference
    item_id = add_feedback(db_session, support_reference=reference)
    page = auth_client.get(f"/admin/feedback/{item_id}")
    assert page.status_code == 200
    assert guidance in page.text
    assert ("Prepare Access Recovery" in page.text) is can_prepare


def test_inconsistent_download_reference_requires_fallback_investigation(
    auth_client, db_session, admin_csrf
):
    sale = paid_sale(db_session)
    grant = sale.items[0].download_entitlement
    sale.items[0].product_release_id = None
    item_id = add_feedback(
        db_session, email=sale.customer_email, support_reference=grant.support_reference
    )

    page = auth_client.get(f"/admin/feedback/{item_id}")
    assert page.context["purchase"] is None
    assert "inconsistent fulfillment" in page.text
    assert "Review and confirm this candidate" in page.text
    assert "Prepare Access Recovery" not in page.text


@pytest.mark.parametrize(
    ("endpoint", "data"),
    [
        (
            "purchase/confirm",
            {
                "purchase_email": "buyer@example.com",
                "purchase_reference": "PAY-ABCDEFGHJKMNPQ",
            },
        ),
        ("purchase-access/1/prepare", {"identity": "a" * 64}),
        (
            "purchase-access/1/send",
            {"identity": "a" * 64, "recovery_id": 1, "expected_attempt_count": 0},
        ),
    ],
)
def test_workspace_mutations_require_admin(client, endpoint, data):
    assert client.post(f"/admin/feedback/1/{endpoint}", data=data).status_code == 403


def test_admin_recovery_guards_tampered_stale_and_unconfirmed_selections(
    auth_client, db_session, admin_csrf, monkeypatch
):
    sale = paid_sale(db_session)
    outsider = Sale(
        customer_email="outsider@example.com", currency="EUR", amount=Decimal("11")
    )
    db_session.add(outsider)
    db_session.commit()
    feedback_id = add_feedback(
        db_session, email=sale.customer_email, support_reference="malformed"
    )
    other_feedback = add_feedback(
        db_session, email=sale.customer_email, support_reference=sale.sale_reference
    )
    path = f"/admin/feedback/{feedback_id}"
    access = f"{path}/purchase-access/{sale.id}"
    candidate = auth_client.get(path)
    assert "stored reference is malformed" in candidate.text
    assert (
        'name="purchase_reference"' in candidate.text and " checked" in candidate.text
    )
    assert (
        auth_client.post(f"{access}/prepare", data={"identity": "a" * 64}).status_code
        == 403
    )
    assert (
        auth_client.post(
            f"{access}/send",
            data={"identity": "a" * 64, "recovery_id": 1, "expected_attempt_count": 0},
        ).status_code
        == 403
    )
    page = auth_client.post(
        path + "/purchase/confirm", data=confirm_data(candidate, sale)
    )
    fields = prepare_data(page)
    assert (
        auth_client.post(
            f"{access}/prepare", data=fields | {"invalidate_previous": ""}
        ).status_code
        == 400
    )
    assert (
        auth_client.post(
            f"{path}/purchase-access/{outsider.id}/prepare", data=fields
        ).status_code
        == 403
    )
    assert (
        auth_client.post(
            f"/admin/feedback/{other_feedback}/purchase-access/{sale.id}/prepare",
            data=fields,
        ).status_code
        == 403
    )
    monkeypatch.setattr(
        "app.web.feedback_workspace.time", lambda: datetime.now(UTC).timestamp() + 1801
    )
    assert auth_client.post(f"{access}/prepare", data=fields).status_code == 409
    assert db_session.query(PurchaseAccessRecovery).count() == 0


@pytest.mark.parametrize(
    ("provider_failure", "status", "text"),
    [
        (None, "accepted", "Mailbox delivery is unconfirmed"),
        (EmailTransportAmbiguousError, "ambiguous", "acceptance is uncertain"),
        (EmailTransportDefinitiveError, "failed", "Check the recorded outcome"),
    ],
)
def test_workspace_uses_existing_recovery_and_contact_recipient_boundaries(
    auth_client,
    db_session,
    admin_csrf,
    monkeypatch,
    caplog,
    provider_failure,
    status,
    text,
):
    configure_email(monkeypatch)
    monkeypatch.setattr(settings, "PURCHASE_EMAIL_DELIVERY_ENABLED", True)
    recovery_transport = Mock(
        return_value=EmailTransportResult("sandbox-provider-acceptance")
    )
    if provider_failure is not None:
        recovery_transport.side_effect = provider_failure("Private provider response")
    monkeypatch.setattr(
        "app.services.resend_email_transport.ResendEmailTransport.send",
        recovery_transport,
    )
    ordinary_mail = Mock()
    monkeypatch.setattr("app.services.mail_service.send_email", ordinary_mail)

    sale = paid_sale(db_session, language="ru")
    grant = sale.items[0].download_entitlement
    grant.attempt_count = settings.DOWNLOAD_MAX_ATTEMPTS
    old_token, old_ref = grant.download_token, grant.support_reference
    sale_id, buyer = sale.id, sale.customer_email
    feedback_id = add_feedback(
        db_session,
        support_reference=sale.sale_reference,
        admin_reply="We checked your request.",
    )
    path = f"/admin/feedback/{feedback_id}"
    access = f"{path}/purchase-access/{sale_id}"
    page = auth_client.get(path)
    fields = prepare_data(page, corrected_email="injected@example.com")
    assert (
        auth_client.post(
            f"{access}/prepare", data=fields, follow_redirects=False
        ).status_code
        == 303
    )
    replay = auth_client.post(f"{access}/prepare", data=fields, follow_redirects=False)
    assert replay.headers["location"].endswith("recovery_result=already_prepared")
    recovery_transport.assert_not_called()

    db_session.expire_all()
    sale = db_session.get(Sale, sale_id)
    grant = sale.items[0].download_entitlement
    recovery = db_session.query(PurchaseAccessRecovery).one()
    new_token = grant.download_token
    assert new_token != old_token
    assert grant.support_reference == old_ref and grant.attempt_count == 0
    assert grant.expires_at - recovery.verified_at == timedelta(hours=24)
    assert sale.customer_email == recovery.recipient == buyer
    recovery_id = recovery.id
    db_session.rollback()

    page = auth_client.get(path)
    send = recovery_data(page) | {
        "recovery_id": recovery_id,
        "expected_attempt_count": 0,
    }
    assert (
        auth_client.post(
            f"{access}/send", data=send, follow_redirects=False
        ).status_code
        == 303
    )
    assert (
        auth_client.post(
            f"{access}/send", data=send, follow_redirects=False
        ).status_code
        == 303
    )
    recovery_transport.assert_called_once()
    mail = recovery_transport.call_args.args[0]
    assert mail.recipient == buyer
    assert "SmartBudget" in mail.subject and "покуп" in mail.text_body.lower()
    assert mail.idempotency_key == f"purchase-access-recovery/{recovery_id}"

    result = auth_client.get(path)
    assert result.context["purchase"].recovery.delivery_status == status
    assert text in result.text
    assert "Recent recovery history" in result.text
    for private in (old_token, new_token, "Private provider response"):
        assert private not in result.text and private not in caplog.text

    db_session.expire_all()
    assert (
        db_session.get(Sale, sale_id).items[0].download_entitlement.download_token
        == new_token
    )
    assert not db_session.get(FeedbackMessage, feedback_id).is_resolved
    assert auth_client.post(path + "/resolve").status_code == 200
    assert auth_client.post(path + "/resolve").status_code == 200
    ordinary_mail.assert_not_called()
    assert auth_client.post(path + "/send-email").status_code == 200
    ordinary_mail.assert_called_once()
    assert ordinary_mail.call_args.kwargs["to_email"] == "contact@example.com"


@pytest.mark.parametrize("change", ["email", "refund"])
def test_workspace_rechecks_sale_changes_after_render(
    auth_client, db_session, admin_csrf, change
):
    sale = paid_sale(db_session)
    sale_id = sale.id
    feedback_id = add_feedback(db_session, support_reference=sale.sale_reference)
    path = f"/admin/feedback/{feedback_id}"
    page = auth_client.get(path)
    if change == "email":
        sale.customer_email = "changed@example.com"
    else:
        db_session.add(
            RefundOperation(
                sale_id=sale.id,
                amount=sale.amount,
                currency=sale.currency,
                payment_provider=sale.payment_provider,
                external_payment_id=sale.external_payment_id,
            )
        )
    db_session.commit()

    response = auth_client.post(
        f"{path}/purchase-access/{sale_id}/prepare", data=prepare_data(page)
    )
    assert response.status_code == 409
    assert db_session.query(PurchaseAccessRecovery).count() == 0
