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
