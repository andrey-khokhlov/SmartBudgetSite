import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Event
from unittest.mock import Mock

from sqlalchemy import inspect, select
from sqlalchemy.orm import Session

from app.models.download_entitlement import DownloadEntitlement
from app.models.lava_top_batch_recovery import (
    LavaTopBatchCheckpoint,
    LavaTopBatchEvidence,
)
from app.models.lava_top_payment_recovery import (
    LavaTopPaymentRecovery,
    LavaTopRecoveryCooldown,
)
from app.models.purchase_email_delivery import PurchaseEmailDelivery
from app.models.sale import Sale
from app.schemas.webhooks import NormalizedPaymentEvent, PaymentOutcome
from app.services import lava_top_batch_recovery_service as batch
from app.services import lava_top_payment_recovery_service as recovery
from app.services import payment_delivery_orchestration_service as delivery
from tests.services.test_lava_top_batch_recovery import (
    NOW,
    add_sale,
    assert_aged_fallback_after_failed_batch,
    completed,
    configure_batch,
    lookup_records,
    run,
)
from tests.test_purchase_email_failure_classification_postgres import (  # noqa: F401
    disposable_postgres,
)

PREVIOUS = "d70fa8bc2194"


def test_aged_fallback_after_postgres_transaction_failure(
    disposable_postgres, monkeypatch  # noqa: F811
):
    engine, env = disposable_postgres
    migration = subprocess.run(
        [sys.executable, "-B", "-m", "alembic", "upgrade", "head"],
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert migration.returncode == 0, migration.stderr
    configure_batch(monkeypatch)
    with Session(engine) as db:
        assert_aged_fallback_after_failed_batch(db, monkeypatch, "record_evidence")


def test_batch_migration_preserves_sales_and_webhook_wins_row_lock(
    disposable_postgres, monkeypatch  # noqa: F811
):
    engine, env = disposable_postgres
    configure_batch(monkeypatch)

    def alembic(*args, expected=0):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "alembic", *args],
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert result.returncode == expected, result.stderr
        return result

    alembic("upgrade", PREVIOUS)
    winning_invoice, paid, refunded, unknown = (completed() for _ in range(4))
    with Session(engine) as db:
        sale_id = add_sale(db, winning_invoice)
        db.add(
            LavaTopPaymentRecovery(
                sale_id=sale_id,
                last_checked_at=NOW - timedelta(days=1),
                next_check_at=NOW + timedelta(days=3),
                last_outcome="non_terminal",
            )
        )
        for status, invoice in (("paid", paid), ("refunded", refunded)):
            db.add(
                Sale(
                    customer_email="legacy@example.test",
                    amount=50,
                    currency="RUB",
                    payment_provider="lava_top",
                    external_payment_id=invoice.invoice_id,
                    payment_status=status,
                    created_at=NOW - timedelta(days=4),
                )
            )
        db.add(
            LavaTopRecoveryCooldown(
                id=1, until=NOW - timedelta(minutes=5), consecutive_provider_failures=1
            )
        )
        db.commit()
        rows_before = db.execute(
            select(Sale.id, Sale.external_payment_id, Sale.payment_status).order_by(
                Sale.id
            )
        ).all()

    alembic("upgrade", "head")
    alembic("check")
    assert "provider_recovery_incidents" in inspect(engine).get_table_names()
    with Session(engine) as db:
        assert (
            db.execute(
                select(Sale.id, Sale.external_payment_id, Sale.payment_status).order_by(
                    Sale.id
                )
            ).all()
            == rows_before
        )
        assert db.get(LavaTopRecoveryCooldown, 1).consecutive_provider_failures == 1

    before_sale_lock, webhook_holds_lock, release_webhook = Event(), Event(), Event()
    fulfill = Mock()
    monkeypatch.setattr(
        delivery, "deliver_purchase_email_after_payment_commit", fulfill
    )
    original_lock = batch.get_sale_for_payment_reconciliation

    def capture_batch_lock(*args, **kwargs):
        before_sale_lock.set()
        return original_lock(*args, **kwargs)

    monkeypatch.setattr(
        batch, "get_sale_for_payment_reconciliation", capture_batch_lock
    )
    evidence = [winning_invoice, refunded, paid, unknown]

    def webhook():
        with Session(engine) as db:
            original_lock(
                db,
                payment_provider="lava_top",
                external_payment_id=winning_invoice.invoice_id,
            )
            webhook_holds_lock.set()
            assert release_webhook.wait(10)
            delivery.reconcile_payment_and_deliver(
                db,
                NormalizedPaymentEvent(
                    provider="lava_top",
                    external_payment_id=winning_invoice.invoice_id,
                    outcome=PaymentOutcome.SUCCESS,
                    amount=winning_invoice.amount,
                    currency=winning_invoice.currency,
                ),
            )

    def batch_job(now=NOW):
        with Session(engine) as db:
            return run(db, lookup_records(evidence), now=now)

    with ThreadPoolExecutor(max_workers=2) as jobs:
        hook = jobs.submit(webhook)
        try:
            assert webhook_holds_lock.wait(10)
            batch_pass = jobs.submit(batch_job)
            assert before_sale_lock.wait(10)
            with Session(engine) as db:
                assert (
                    recovery.run_lava_top_payment_recovery(db)["status"]
                    == "already_running"
                )
        finally:
            release_webhook.set()
        hook.result(timeout=10)
        result = batch_pass.result(timeout=10)

    assert result["batch"]["by_outcome"] == {
        "already_paid": 2,
        "already_refunded": 1,
        "unknown_ownership": 1,
    }
    assert batch_job(NOW + timedelta(days=1))["batch"]["status"] == "completed"
    fulfill.assert_called_once()
    with Session(engine) as db:
        assert db.get(Sale, sale_id).payment_status == "paid"
        assert db.query(Sale).filter_by(payment_status="refunded").count() == 1
        assert db.query(DownloadEntitlement).count() == 1
        assert db.query(PurchaseEmailDelivery).count() == 1
        assert db.query(LavaTopBatchEvidence).one().invoice_id == unknown.invoice_id
        assert db.get(LavaTopBatchCheckpoint, 1).completed_through is not None
    assert (
        "batch recovery history would be lost"
        in alembic("downgrade", PREVIOUS, expected=1).stderr
    )
