from datetime import UTC, datetime
from urllib.parse import parse_qs, urlsplit

import pytest
from playwright.sync_api import expect, sync_playwright

import tests.services.test_payment_reconciliation_service as payment_tests
from app.core.config import settings
from app.core.db import Base
from app.dependencies import ADMIN_COOKIE_NAME
from app.models.enums import PaymentStatus
from app.models.refund_request import RefundRequest
from browser_tests.test_feedback_form import _running_app


@pytest.mark.browser
@pytest.mark.parametrize("width", [390, 1280])
def test_admin_refund_workspaces_and_gmail_transition(
    review_sessions, monkeypatch, tmp_path, width
):
    monkeypatch.setattr(settings, "APP_ENV", "test")
    monkeypatch.setattr(settings, "ADMIN_TOKEN", "test-refund-workspaces-admin")
    monkeypatch.setattr(settings, "SECRET_KEY", "test-refund-workspaces-csrf")
    email = "buyer+" + "a" * 58 + "@example.com"
    with review_sessions() as db:
        Base.metadata.create_all(db.get_bind())
        sale = payment_tests.create_pending_sale(db)
        sale.payment_status = PaymentStatus.PAID
        sale.customer_email = email
        sale.items[0].item_name = "SmartBudget Standard & Consultation notes"
        entry = RefundRequest(
            submission_token="f" * 64,
            sale_id=sale.id,
            purchase_reference=sale.sale_reference,
            customer_email=email,
            submitted_at=datetime.now(UTC),
            language="en",
            composition="product",
            status="pending",
        )
        db.add(entry)
        db.flush()
        sale_id, request_id = sale.id, entry.id
        db.commit()

    with _running_app() as base_url, sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chromium")
        context = browser.new_context(viewport={"width": width, "height": 900})
        context.add_cookies(
            [
                {
                    "name": ADMIN_COOKIE_NAME,
                    "value": settings.ADMIN_TOKEN,
                    "url": base_url,
                }
            ]
        )
        context.route(
            "https://mail.google.com/**",
            lambda route: route.fulfill(status=200, body="Gmail compose test"),
        )
        page = context.new_page()
        page.goto(f"{base_url}/admin/sales/{sale_id}")
        expect(page.get_by_role("region", name="Full refund")).to_contain_text(
            "Do not identify a transaction using email or amount alone."
        )
        expect(
            page.get_by_role("region", name="Customer refund requests")
        ).to_contain_text("Response to customer required")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=tmp_path / "sale-details.png", full_page=True)

        page.get_by_role("link", name="Open Refund Requests").click()
        request = page.get_by_role("region", name=f"Request #{request_id}")
        expect(
            request.get_by_role("button", name="Mark first response sent")
        ).to_be_visible()
        expect(
            request.get_by_role("link", name="open the draft in this tab")
        ).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=tmp_path / "refund-requests.png", full_page=True)
        with context.expect_page() as gmail_page:
            request.get_by_role("link", name="Prepare email in Gmail").click()
        popup = gmail_page.value
        popup.wait_for_load_state()
        assert parse_qs(urlsplit(popup.url).query)["to"] == [email]
        expect(popup.locator("body")).to_contain_text("Gmail compose test")
        expect(request).to_contain_text("Response to customer required")
        browser.close()

    with review_sessions() as db:
        entry = db.get(RefundRequest, request_id)
        assert entry.status == "pending"
        assert entry.first_responded_at is None and entry.closed_at is None


@pytest.mark.browser
@pytest.mark.parametrize("width", [390, 1280])
def test_sales_filter_and_purchase_recovery_form(review_sessions, monkeypatch, width):
    from app.models.sale import Sale
    from tests.services.test_purchase_access_recovery import create_paid_recovery_sale

    monkeypatch.setattr(settings, "APP_ENV", "test")
    monkeypatch.setattr(settings, "ADMIN_TOKEN", "test-sales-admin")
    monkeypatch.setattr(settings, "SECRET_KEY", "test-sales-recovery")
    with review_sessions() as db:
        Base.metadata.create_all(db.get_bind())
        paid_id = create_paid_recovery_sale(db)
        db.add(
            Sale(
                customer_email="pending-browser@example.test",
                amount=39,
                currency="EUR",
                payment_status=PaymentStatus.PENDING,
            )
        )
        db.commit()

    with _running_app() as base_url, sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chromium")
        context = browser.new_context(viewport={"width": width, "height": 900})
        context.add_cookies(
            [
                {
                    "name": ADMIN_COOKIE_NAME,
                    "value": settings.ADMIN_TOKEN,
                    "url": base_url,
                }
            ]
        )
        page = context.new_page()
        page.goto(f"{base_url}/admin/sales")
        status = page.get_by_label("Status:", exact=True)
        expect(status).to_have_value("commercial")
        expect(
            page.get_by_text("pending-browser@example.test", exact=True)
        ).to_have_count(0)
        status.select_option("pending")
        page.get_by_role("button", name="Apply", exact=True).click()
        expect(
            page.get_by_text("pending-browser@example.test", exact=True)
        ).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

        page.get_by_role("link", name="Reset").click()
        page.locator(f'a[href="/admin/sales/{paid_id}"]').click()
        recovery = page.get_by_role("region", name="Purchase access recovery")
        reason = recovery.get_by_label("Reason", exact=True)
        email = recovery.get_by_label("Corrected purchase email (optional)")
        form = recovery.locator("form")
        expect(reason).to_have_attribute("rows", "4")
        form_width = form.bounding_box()["width"]
        assert reason.bounding_box()["width"] == pytest.approx(form_width, abs=1)
        assert email.bounding_box()["width"] == pytest.approx(form_width, abs=1)
        assert 50 <= reason.bounding_box()["height"] <= 120
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not form.evaluate("form => form.checkValidity()")
        recovery.get_by_role("checkbox").check()
        reason.fill(
            "Verified purchase ownership and confirmed the requested email correction."
        )
        email.fill("corrected@example.com")
        recovery.get_by_role("button", name="Prepare recovery").click()
        expect(recovery).to_contain_text("Recovery result: prepared")
        expect(
            recovery.get_by_role("button", name="Send recovery email")
        ).to_be_visible()
        browser.close()
