from contextlib import nullcontext
from dataclasses import replace
from datetime import UTC, datetime, timedelta, timezone
from decimal import Decimal
from unittest.mock import Mock
from uuid import UUID, uuid4

import httpx
import pytest
from sqlalchemy import insert, select

from app.core.config import Settings, settings
from app.models.download_entitlement import DownloadEntitlement
from app.models.lava_top_batch_recovery import (
    LavaTopBatchCheckpoint,
    LavaTopBatchEvidence,
    ProviderRecoveryIncident,
    ProviderRecoveryNotification,
)
from app.models.lava_top_payment_recovery import LavaTopRecoveryCooldown
from app.models.purchase_email_delivery import PurchaseEmailDelivery
from app.models.sale import Sale
from app.services import lava_top_batch_recovery_service as batch
from app.services import lava_top_payment_recovery_service as recovery
from app.services import payment_delivery_orchestration_service as delivery
from app.services import purchase_alert_dispatcher_service as dispatcher
from app.services.lava_top import client
from tests.services.test_lava_top_payment_recovery_service import (
    make_pending,
    make_sale,
)

START = datetime(2026, 11, 12, tzinfo=UTC)
NOW = START + timedelta(days=1, hours=2)
CONTROL = client.LavaTopCompletedInvoice(
    str(UUID(int=42)), START - timedelta(days=3), Decimal(50), "RUB"
)
CONTROL_CREATED = CONTROL.executed_at - timedelta(minutes=5)


def configure_batch(monkeypatch):
    monkeypatch.setattr(settings, "LAVA_TOP_BATCH_MODE", "validate")
    monkeypatch.setattr(settings, "LAVA_TOP_BATCH_START_DATE", START.date())
    monkeypatch.setattr(
        settings, "LAVA_TOP_BATCH_CONTROL_INVOICE", UUID(CONTROL.invoice_id)
    )
    monkeypatch.setattr(settings, "LAVA_TOP_BATCH_CONTROL_CREATED_AT", CONTROL_CREATED)
    monkeypatch.setattr(
        settings, "LAVA_TOP_BATCH_CONTROL_EXECUTED_AT", CONTROL.executed_at
    )
    monkeypatch.setattr(settings, "LAVA_TOP_RECOVERY_MAX_LOOKUPS", 20)
    monkeypatch.setattr(settings, "PURCHASE_EMAIL_DELIVERY_ENABLED", False)


@pytest.fixture
def configured(monkeypatch):
    configure_batch(monkeypatch)
    monkeypatch.setattr(
        recovery, "lock_recovery_pass", lambda engine: nullcontext(True)
    )


def completed(invoice_id=None, when=START + timedelta(hours=4)):
    return client.LavaTopCompletedInvoice(
        invoice_id or str(uuid4()), when, Decimal(50), "RUB"
    )


def add_sale(db, invoice, *, status="pending"):
    sale_id = make_sale(db)
    sale = db.get(Sale, sale_id)
    sale.created_at = START - timedelta(days=3)
    sale.external_payment_id = invoice.invoice_id
    sale.payment_status = status
    db.commit()
    return sale_id


def lookup_records(records, *, creation=(), execution=(CONTROL,), on_window=None):
    def lookup(begin, end, *, page, size):
        if begin <= CONTROL_CREATED <= end:
            found = creation
        elif begin <= CONTROL.executed_at <= end:
            found = execution
        else:
            if on_window:
                on_window(begin, end, page)
            found = [record for record in records if begin <= record.executed_at <= end]
        offset = (page - 1) * size
        return client.LavaTopCompletedPage(
            tuple(found[offset : offset + size]), page, size, len(found)
        )

    return Mock(side_effect=lookup)


def run(db, lookup, *, now=NOW, individual=None):
    def guarded(*args, **kwargs):
        assert not db.in_transaction()
        return lookup(*args, **kwargs)

    individual = individual or Mock(
        side_effect=lambda invoice_id: client.LavaTopInvoiceDetails(
            invoice_id, client.LavaTopInvoiceStatus.IN_PROGRESS
        )
    )
    return recovery.run_lava_top_payment_recovery(
        db,
        batch_lookup=guarded,
        invoice_lookup=individual,
        clock=lambda: now,
        elapsed_clock=lambda: 0,
    )


def test_list_client_validates_evidence_and_sends_explicit_utc(monkeypatch):
    monkeypatch.setattr(settings, "LAVA_TOP_API_KEY", "mock-key")
    invoice = completed()
    record = {
        "id": invoice.invoice_id,
        "datetime": invoice.executed_at.isoformat(),
        "status": "COMPLETED",
        "receipt": {"amount": 50.0, "currency": "RUB"},
        "buyer": {"email": "ignored@example.test"},
        "anotherCompatibleField": 10,
    }
    response = {"page": 1, "size": 20, "total": 1, "items": [record]}
    get = Mock(
        side_effect=lambda *a, **k: httpx.Response(
            200,
            json=response,
            request=httpx.Request("GET", "https://mock.example.test"),
        )
    )
    monkeypatch.setattr(client.httpx, "get", get)
    east = timezone(timedelta(hours=3))
    assert client.list_completed_invoices(
        START.astimezone(east), NOW, page=1, size=20
    ).items == (invoice,)
    assert get.call_args.kwargs["params"] == {
        "beginDate": "2026-11-12T00:00:00Z",
        "endDate": "2026-11-13T02:00:00Z",
        "invoiceStatuses": "COMPLETED",
        "page": 1,
        "size": 20,
    }
    for changed in (
        {"id": "invalid"},
        {"status": "IN_PROGRESS"},
        {"status": "UNEXPECTED"},
        {"datetime": "2026-11-12T13:00:00"},
        {"receipt": {"amount": "NaN", "currency": "RUB"}},
        {"receipt": {"amount": -1, "currency": "RUB"}},
        {"receipt": {"amount": 50}},
    ):
        response["items"] = [record | changed]
        with pytest.raises(client.LavaTopResponseError):
            client.list_completed_invoices(START, NOW, page=1, size=20)
    response["items"] = [record | {"receipt": {"amount": 0, "currency": "RUB"}}]
    assert (
        client.list_completed_invoices(START, NOW, page=1, size=20).items[0].amount == 0
    )
    del response["total"]
    with pytest.raises(client.LavaTopResponseError):
        client.list_completed_invoices(START, NOW, page=1, size=20)


def test_active_mode_requires_configuration():
    with pytest.raises(ValueError, match="requires a start date"):
        Settings(_env_file=None, LAVA_TOP_BATCH_MODE="active")


def test_overlap_restart_catch_up_and_late_payment(db_session, configured, monkeypatch):
    late = completed(when=START + timedelta(hours=3))
    sale_id = add_sale(db_session, late)
    deliver = Mock()
    monkeypatch.setattr(
        delivery, "deliver_purchase_email_after_payment_commit", deliver
    )
    visible = []
    windows = []
    lookup = lookup_records(
        visible, on_window=lambda begin, end, page: windows.append((begin, end))
    )
    assert run(db_session, lookup)["batch"]["status"] == "completed"
    assert lookup.call_count == 3
    assert run(db_session, lookup)["batch"]["status"] == "not_due"
    assert lookup.call_count == 3
    visible.append(late)
    for days in (3, 3):
        with type(db_session)(bind=db_session.get_bind()) as session:
            assert (
                run(session, lookup, now=NOW + timedelta(days=days))["batch"]["status"]
                == "completed"
            )
    assert windows == [
        (START, START + batch.DAY),
        (START, START + 2 * batch.DAY),
        (START + batch.DAY, START + 3 * batch.DAY),
    ]
    assert db_session.get(Sale, sale_id).payment_status == "paid"
    assert db_session.query(DownloadEntitlement).count() == 1
    assert db_session.query(PurchaseEmailDelivery).count() == 1
    deliver.assert_called_once()
    assert (
        db_session.get(LavaTopBatchCheckpoint, 1).completed_through.replace(tzinfo=UTC)
        == START + 3 * batch.DAY
    )


@pytest.mark.parametrize("mode", ["validate", "active", "disabled"])
def test_aged_polling_activation_and_rollback(
    db_session, configured, monkeypatch, mode
):
    run(db_session, lookup_records([]))
    monkeypatch.setattr(settings, "LAVA_TOP_BATCH_MODE", mode)
    make_pending(db_session, "recent", timedelta(minutes=10))
    make_pending(db_session, "aged", timedelta(days=3))
    db_session.commit()
    lookup = Mock(
        side_effect=lambda invoice_id: client.LavaTopInvoiceDetails(
            invoice_id, client.LavaTopInvoiceStatus.IN_PROGRESS
        )
    )
    assert (
        run(db_session, lookup_records([]), individual=lookup)["status"] == "completed"
    )
    assert {call.args[0] for call in lookup.call_args_list} == (
        {"recent"} if mode == "active" else {"recent", "aged"}
    )


@pytest.mark.parametrize(
    "bad",
    ["repeated", "incomplete", "wrong_page", "total_changed", "outside", "budget"],
)
def test_invalid_or_incomplete_pages_never_apply_payments(db_session, configured, bad):
    invoice = completed()
    sale_id = add_sale(db_session, invoice)
    records = [invoice, *(completed() for _ in range(20))]
    if bad == "outside":
        records[0] = replace(invoice, executed_at=START - batch.DAY)
    if bad == "budget":
        records += [completed() for _ in range(360)]
    control = lookup_records([])

    def lookup(begin, end, *, page, size):
        if begin < START:
            return control(begin, end, page=page, size=size)
        if page == 1:
            return client.LavaTopCompletedPage(
                tuple(records[:size]), 1, size, len(records)
            )
        return client.LavaTopCompletedPage(
            tuple(
                []
                if bad == "incomplete"
                else [invoice if bad == "repeated" else records[-1]]
            ),
            1 if bad == "wrong_page" else page,
            size,
            22 if bad == "total_changed" else len(records),
        )

    result = run(db_session, lookup)
    assert result["batch"]["status"] == (
        "request_budget_exhausted" if bad == "budget" else batch.API_CONTRACT
    )
    assert db_session.get(LavaTopBatchCheckpoint, 1).completed_through is None
    assert db_session.get(Sale, sale_id).payment_status == "pending"
    assert db_session.query(DownloadEntitlement).count() == 0


@pytest.mark.parametrize("condition", [batch.MISSING_CONTROL, batch.SEMANTIC_CONTRACT])
def test_control_failures_deduplicate_and_restore_fallback(
    db_session, configured, monkeypatch, condition
):
    run(db_session, lookup_records([]))
    monkeypatch.setattr(settings, "LAVA_TOP_BATCH_MODE", "active")
    bad = (
        lookup_records([], execution=())
        if condition == batch.MISSING_CONTROL
        else lookup_records([], creation=(CONTROL,))
    )
    tomorrow = NOW + batch.DAY
    assert run(db_session, bad, now=tomorrow)["batch"]["status"] == condition
    assert run(db_session, bad, now=tomorrow)["batch"]["aged_polling"] is True
    assert db_session.query(ProviderRecoveryIncident).one().condition == condition
    assert db_session.query(ProviderRecoveryNotification).count() == 2
    assert (
        db_session.get(LavaTopBatchCheckpoint, 1).completed_through.replace(tzinfo=UTC)
        == START + batch.DAY
    )
    db_session.rollback()
    assert (
        run(db_session, lookup_records([]), now=tomorrow)["batch"]["status"]
        == "completed"
    )
    assert db_session.query(ProviderRecoveryIncident).one().resolved_at is not None


def test_unknown_evidence_is_visible_and_notifications_are_deduplicated(
    db_session, configured, monkeypatch
):
    first, second = completed(), completed(when=START + batch.DAY)
    paid = completed()
    paid_id = add_sale(db_session, paid, status="refunded")
    records = [first, paid]
    result = run(db_session, lookup_records(records))
    assert result["batch"]["by_outcome"] == {
        "unknown_ownership": 1,
        "already_refunded": 1,
    }
    records.append(second)
    run(db_session, lookup_records(records), now=NOW + batch.DAY)
    assert set(db_session.scalars(select(LavaTopBatchEvidence.invoice_id))) == {
        first.invoice_id,
        second.invoice_id,
    }
    assert db_session.query(Sale).one().id == paid_id
    assert db_session.get(Sale, paid_id).payment_status == "refunded"
    assert db_session.query(ProviderRecoveryIncident).count() == 1
    assert db_session.query(ProviderRecoveryNotification).count() == 2
    assert not db_session.query(PurchaseEmailDelivery).count()
    db_session.rollback()

    monkeypatch.setattr(settings, "PURCHASE_ALERT_DELIVERY_ENABLED", True)
    telegram, smtp = Mock(return_value="temporary"), Mock(return_value=None)
    monkeypatch.setattr(dispatcher, "send_telegram_alert", telegram)
    monkeypatch.setattr(dispatcher, "send_smtp_alert", smtp)
    result = dispatcher.dispatch_purchase_alerts(
        db_session, clock=lambda: NOW + batch.DAY
    )
    assert result["provider_recovery"]["attempted"] == 2
    assert all(
        first.invoice_id not in call_args.args[0]
        for call_args in telegram.call_args_list + smtp.call_args_list
    )
    assert "provider_recovery" not in dispatcher.dispatch_purchase_alerts(
        db_session, clock=lambda: NOW + batch.DAY
    )
    for row in db_session.scalars(select(LavaTopBatchEvidence)):
        row.reviewed_at = NOW + batch.DAY
    db_session.commit()
    run(db_session, lookup_records(records), now=NOW + 2 * batch.DAY)
    assert db_session.query(ProviderRecoveryIncident).one().resolved_at is not None
    db_session.rollback()
    new = completed(when=START + 3 * batch.DAY)
    run(db_session, lookup_records(records + [new]), now=NOW + 3 * batch.DAY)
    assert db_session.query(ProviderRecoveryIncident).count() == 2


@pytest.mark.parametrize("change", [{"amount": Decimal(51)}, {"currency": "EUR"}, {}])
def test_conflicting_sale_evidence_is_parked_for_review(db_session, configured, change):
    invoice = completed()
    sale_id = add_sale(db_session, invoice, status="pending" if change else "failed")
    response = run(db_session, lookup_records([replace(invoice, **change)]))
    assert response["batch"]["by_outcome"] == {batch.CONFLICT: 1}
    assert db_session.query(LavaTopBatchEvidence).one().sale_id == sale_id
    assert db_session.get(Sale, sale_id).payment_status == (
        "pending" if change else "failed"
    )


def fail_batch_write(db, **kwargs):
    db.execute(
        insert(LavaTopBatchEvidence).values(invoice_id="invalid", condition="invalid")
    )


def assert_aged_fallback_after_failed_batch(db, monkeypatch, failure_point):
    assert run(db, lookup_records([]))["batch"]["status"] == "completed"
    monkeypatch.setattr(settings, "LAVA_TOP_BATCH_MODE", "active")
    clock = NOW + batch.DAY
    payment = completed(when=clock - timedelta(hours=4))
    sale_id = add_sale(db, payment)
    make_pending(db, "aged-invoice", timedelta(days=3))
    db.commit()
    email = Mock()
    monkeypatch.setattr(delivery, "deliver_purchase_email_after_payment_commit", email)
    individual = Mock(
        return_value=client.LavaTopInvoiceDetails(
            "aged-invoice", client.LavaTopInvoiceStatus.IN_PROGRESS
        )
    )
    payments = [payment]
    if failure_point == "record_evidence":
        payments.append(completed(when=payment.executed_at))
    lookup = lookup_records(payments)
    with monkeypatch.context() as failed_write:
        failed_write.setattr(batch, failure_point, fail_batch_write)
        result = run(db, lookup, now=clock, individual=individual)

    assert result["batch"]["status"] == "processing_failed"
    assert result["batch"]["aged_polling"] is False
    assert result["batch"]["by_outcome"] == {"recovered": 1}
    individual.assert_not_called()
    checkpoint = db.get(LavaTopBatchCheckpoint, 1)
    assert batch._utc(checkpoint.completed_through) == START + batch.DAY
    assert batch._utc(checkpoint.last_success_at) == NOW
    assert batch._utc(checkpoint.last_attempt_at) == clock
    assert checkpoint.last_error == "processing_failed"
    assert db.get(Sale, sale_id).payment_status == "paid"
    db.rollback()

    retried = run(db, lookup, now=clock + timedelta(minutes=5), individual=individual)
    assert retried["batch"]["status"] == "completed"
    assert retried["batch"]["aged_polling"] is True
    assert retried["batch"]["by_outcome"]["already_paid"] == 1
    individual.assert_called_once_with("aged-invoice")
    email.assert_called_once()
    assert db.query(DownloadEntitlement).count() == 1
    assert db.query(PurchaseEmailDelivery).count() == 1


@pytest.mark.parametrize("failure_point", ["record_evidence", "clear_cooldown"])
def test_unexpected_write_failure_restores_aged_fallback(
    db_session, configured, monkeypatch, failure_point
):
    assert_aged_fallback_after_failed_batch(db_session, monkeypatch, failure_point)


def test_batch_reports_when_failure_state_cannot_be_saved(
    db_session, configured, monkeypatch
):
    assert run(db_session, lookup_records([]))["batch"]["status"] == "completed"
    monkeypatch.setattr(settings, "LAVA_TOP_BATCH_MODE", "active")
    monkeypatch.setattr(
        batch,
        "record_evidence",
        Mock(side_effect=RuntimeError("private processing error")),
    )
    mark_failed = Mock(side_effect=RuntimeError("private persistence error"))
    monkeypatch.setattr(batch, "record_batch_failure", mark_failed)
    clock = NOW + batch.DAY
    result = run(db_session, lookup_records([completed()]), now=clock)
    mark_failed.assert_called_once_with(db_session, "processing_failed", now=clock)
    assert result["batch"]["status"] == "failure_state_unavailable"
    assert "private" not in str(result)
    checkpoint = db_session.get(LavaTopBatchCheckpoint, 1)
    assert checkpoint.completed_through.replace(tzinfo=UTC) == START + batch.DAY
    assert checkpoint.last_error is None


def test_provider_cooldown_alert_and_catch_up(db_session, configured):
    failed = Mock(side_effect=client.LavaTopRequestError("outage", status_code=503))
    for offset in (0, 5, 15, 35):
        assert (
            run(db_session, failed, now=NOW + timedelta(minutes=offset))["batch"][
                "status"
            ]
            == "provider_unavailable"
        )
    assert (
        db_session.query(ProviderRecoveryIncident).one().condition
        == "provider_unavailable"
    )
    assert db_session.query(ProviderRecoveryNotification).count() == 2
    assert db_session.get(LavaTopBatchCheckpoint, 1).completed_through is None
    db_session.rollback()
    assert (
        run(db_session, failed, now=NOW + timedelta(minutes=36))["batch"]["status"]
        == "cooldown"
    )
    assert failed.call_count == 4
    assert (
        run(db_session, lookup_records([]), now=NOW + 2 * batch.DAY)["batch"]["status"]
        == "completed"
    )
    assert db_session.get(LavaTopRecoveryCooldown, 1) is None


def test_rate_limit_shares_provider_cooldown(db_session, configured):
    failed = Mock(side_effect=client.LavaTopRateLimitError("60"))
    assert run(db_session, failed)["batch"]["status"] == "rate_limited"
    assert (
        run(db_session, failed, now=NOW + timedelta(seconds=1))["batch"]["status"]
        == "cooldown"
    )
    failed.assert_called_once()


def test_preview_is_read_only_even_when_pending_payment_is_visible(
    db_session, configured, monkeypatch
):
    invoice = completed()
    sale_id = add_sale(db_session, invoice)
    provider = lookup_records([invoice])
    monkeypatch.setattr(batch, "list_completed_invoices", provider)
    result = recovery.run_lava_top_payment_recovery(
        db_session, clock=lambda: NOW, check_list=True
    )
    assert result["status"] == "validated"
    assert result["completed_invoices"] == 1
    assert db_session.get(Sale, sale_id).payment_status == "pending"
    assert db_session.get(LavaTopBatchCheckpoint, 1) is None
    assert db_session.query(ProviderRecoveryIncident).count() == 0


def test_checkpoint_lag_opens_one_incident_and_resolves_after_progress(
    db_session, configured
):
    malformed = lookup_records([], execution=())
    run(db_session, malformed)
    delayed = NOW + 2 * batch.DAY
    run(db_session, malformed, now=delayed)
    run(db_session, malformed, now=delayed)
    incidents = {
        row.condition: row
        for row in db_session.scalars(select(ProviderRecoveryIncident))
    }
    assert set(incidents) == {batch.MISSING_CONTROL, "checkpoint_lag"}
    assert db_session.query(ProviderRecoveryNotification).count() == 4
    assert db_session.get(LavaTopBatchCheckpoint, 1).completed_through is None
    db_session.rollback()
    run(db_session, lookup_records([]), now=delayed)
    assert all(
        row.resolved_at is not None
        for row in db_session.scalars(select(ProviderRecoveryIncident))
    )
