from datetime import UTC, datetime, timedelta

import pytest
from playwright.sync_api import expect, sync_playwright

from app.core.config import settings
from app.core.db import Base
from app.models.sale import Sale
from browser_tests.test_feedback_form import _running_app
from tests.services.test_purchase_access_recovery import create_paid_recovery_sale
from tests.web.test_admin_feedback_workspace import add_feedback


@pytest.mark.browser
@pytest.mark.parametrize("width", [1280, 390])
def test_feedback_workspace_navigation_and_purchase_investigation(
    review_sessions, monkeypatch, width
):
    admin_token = "test-feedback-workspace-admin"
    monkeypatch.setattr(settings, "ADMIN_TOKEN", admin_token)
    monkeypatch.setattr(settings, "SECRET_KEY", "isolated-feedback-workspace-browser")
    monkeypatch.setattr(settings, "PURCHASE_EMAIL_DELIVERY_ENABLED", False)
    with review_sessions() as db:
        Base.metadata.create_all(db.get_bind())
        sale = db.get(Sale, create_paid_recovery_sale(db))
        sale.customer_email = "buyer@example.com"
        grant = sale.items[0].download_entitlement
        grant.expires_at = datetime.now(UTC) - timedelta(hours=2)
        buyer, old_token = sale.customer_email, grant.download_token
        feedback_id = add_feedback(db, subject="Browser access case")
        resolved_id = add_feedback(
            db, subject="Resolved browser access case", is_resolved=True
        )
        other_id = add_feedback(
            db, type="general_question", subject="Pre-purchase question"
        )

    with _running_app() as base_url, sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chromium")
        page = browser.new_page(viewport={"width": width, "height": 900})
        page.set_default_timeout(7000)
        page.context.add_cookies(
            [{"name": "admin_token", "value": admin_token, "url": base_url}]
        )
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(f"{base_url}/admin/feedback")
        expect(page.get_by_role("heading", name="Feedback Overview")).to_be_visible()
        expect(page.locator("#feedback-count-open")).to_have_text("2")
        expect(page.locator("#feedback-count-resolved")).to_have_text("1")
        expect(page.locator("#feedback-count-total")).to_have_text("3")
        expect(page.get_by_role("link", name="Pre-purchase question")).to_be_visible()
        expect(
            page.get_by_role("link", name="Resolved browser access case")
        ).to_have_count(0)

        page.get_by_label("Status", exact=True).select_option("all")
        page.get_by_label("Category").select_option("download_issue")
        page.get_by_label("Search feedback").fill("Browser access")
        page.get_by_role("button", name="Apply filters").click()
        expect(page.get_by_role("link", name="Pre-purchase question")).to_have_count(0)
        expect(
            page.locator(f'a[href^="/admin/feedback/{resolved_id}?"]')
        ).to_be_visible()
        page.get_by_role("link", name="Browser access case", exact=True).click()
        expect(
            page.get_by_role("heading", name=f"Feedback #{feedback_id}")
        ).to_be_visible()
        for heading in (
            "Customer & Request",
            "Purchase & Payment",
            "Download Access",
            "Customer Communication",
            "Resolution",
        ):
            expect(
                page.get_by_role("heading", name=heading, exact=True)
            ).to_be_visible()

        expect(page.get_by_text("No matching purchases.")).to_be_visible()
        page.get_by_label("Purchase email", exact=True).fill(buyer)
        page.get_by_role("button", name="Find purchases").click()
        expect(page.get_by_role("radio")).to_be_checked()
        expect(
            page.get_by_role("button", name="Prepare Access Recovery")
        ).to_have_count(0)
        page.get_by_role("button", name="Confirm purchase").click()
        expect(
            page.get_by_text("Purchase confirmed by the operator", exact=False)
        ).to_be_visible()
        expect(page.get_by_text("Expired", exact=True)).to_be_visible()
        expect(
            page.get_by_text("The contact email differs", exact=False)
        ).to_be_visible()
        expect(
            page.get_by_role("button", name="Prepare Access Recovery")
        ).to_be_visible()
        expect(
            page.get_by_role("checkbox", name="I understand", exact=False)
        ).not_to_be_checked()
        expect(page.get_by_role("button", name="Send Recovery Email")).to_have_count(0)
        page.get_by_label("Verification method", exact=True).select_option(
            "provider_dashboard"
        )
        page.get_by_label("Recovery reason").fill(
            "Verified the test purchase in the provider dashboard."
        )
        page.get_by_role(
            "checkbox", name="I independently verified", exact=False
        ).check()
        page.get_by_role("checkbox", name="I understand", exact=False).check()
        page.get_by_role("button", name="Prepare Access Recovery").click()
        expect(page.get_by_text("Active", exact=True)).to_be_visible()
        expect(page.get_by_text("Recovery email delivery is disabled.")).to_be_visible()
        expect(
            page.get_by_role("heading", name="Recent recovery history")
        ).to_be_visible()
        assert old_token not in page.content()
        overflow = page.evaluate("""
            () => Array.from(document.querySelectorAll("body *"))
                .filter(element => element.getBoundingClientRect().right > window.innerWidth)
                .slice(0, 10)
                .map(element => [element.tagName, element.id, element.className,
                    element.getBoundingClientRect().right])
        """)
        assert page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        ), overflow
        page.get_by_role("link", name="Back to Feedback Overview", exact=False).click()
        expect(page.get_by_label("Status", exact=True)).to_have_value("all")
        expect(page.get_by_label("Category")).to_have_value("download_issue")
        expect(page.get_by_label("Search feedback")).to_have_value("Browser access")

        page.goto(f"{base_url}/admin/feedback/{other_id}")
        expect(page.get_by_role("heading", name="Purchase & Payment")).to_have_count(0)
        expect(page.get_by_role("button", name="Save Draft")).to_be_visible()
        assert not errors
        browser.close()
