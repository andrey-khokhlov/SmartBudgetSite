from threading import Event
from unittest.mock import Mock

import pytest
from playwright.sync_api import expect, sync_playwright

from app.core.db import Base
from app.main import app
from app.services.lava_top.client import LavaTopInvoice, LavaTopRequestError
from browser_tests.test_feedback_form import _running_app
from tests.web.test_checkout_initiation import create_checkout_catalog
from tests.web.test_public_consultations import seed_consultations


@pytest.mark.browser
@pytest.mark.parametrize("flow", ["product", "consultation"])
@pytest.mark.parametrize(
    ("lang", "processing", "failure_title", "open_new"),
    [
        (
            "en",
            "Preparing your secure payment page…",
            "Checkout is temporarily unavailable",
            "Open a new checkout form",
        ),
        (
            "ru",
            "Подготавливаем страницу безопасной оплаты…",
            "Оплата временно недоступна",
            "Открыть новую форму оплаты",
        ),
    ],
)
def test_native_checkout_processing_and_recovery(
    review_sessions, monkeypatch, flow, lang, processing, failure_title, open_new
):
    with review_sessions() as db:
        Base.metadata.create_all(db.get_bind())
        if flow == "product":
            product = create_checkout_catalog(db, slug="smartbudget-int-standard")
            path = f"/checkout/{product.slug}"
        else:
            offer_id = seed_consultations(db)["EUR"]
            path = f"/consultations/checkout/{offer_id}"

    first_invoice_can_fail = Event()

    def create_invoice(**kwargs):
        if provider.call_count == 1:
            assert first_invoice_can_fail.wait(timeout=15)
            raise LavaTopRequestError("mocked checkout failure")
        return LavaTopInvoice("browser-private-invoice", pay_url)

    provider = Mock(side_effect=create_invoice)
    monkeypatch.setattr("app.services.payment_service.create_invoice", provider)
    app.state.rate_limiter.reset()

    with _running_app() as base_url, sync_playwright() as playwright:
        pay_url = f"{base_url}/payment/result?lang={lang}"
        browser = playwright.chromium.launch(channel="chromium")
        try:
            page = browser.new_page()
            form = page.locator(".checkout-form")
            button = form.get_by_role("button")
            email = form.locator("input[type=email]")
            token = form.locator("input[name=checkout_attempt]")
            status = form.get_by_role("status")

            checkout_url = f"{base_url}{path}?currency=EUR&lang={lang}"
            page.goto(checkout_url)
            initial_attempt = token.input_value()
            page.reload()
            first_attempt = token.input_value()
            assert first_attempt != initial_attempt

            email.fill("not-an-email")
            button.click()
            assert email.evaluate("element => element.validity.typeMismatch")
            expect(button).to_be_enabled()
            expect(status).to_be_empty()
            provider.assert_not_called()

            email.fill("buyer@example.com")
            runtime = page.context.new_cdp_session(page)
            email.press("Enter", no_wait_after=True)
            # Playwright locators wait for pending navigation. Inspect the live form
            # while the mocked provider still holds the native POST open.
            live_state = runtime.send(
                "Runtime.evaluate",
                {
                    "expression": """(() => {
                        const form = document.querySelector('[data-checkout-form]');
                        const status = form.querySelector('[role=status]');
                        const observed = {
                            visible: status.getBoundingClientRect().height > 0,
                            message: status.textContent,
                            disabled: form.querySelector('button').disabled
                        };
                        form.requestSubmit();
                        return observed;
                    })()""",
                    "returnByValue": True,
                },
            )["result"]["value"]
            assert live_state == {
                "visible": True,
                "message": processing,
                "disabled": True,
            }

            first_invoice_can_fail.set()
            expect(page.get_by_role("heading", name=failure_title)).to_be_visible()
            provider.assert_called_once()
            page.get_by_role("link", name=open_new).click()
            expect(button).to_be_enabled()
            expect(status).to_be_empty()
            assert token.input_value() != first_attempt

            email.fill("buyer@example.com")
            button.click()
            expect(page).to_have_url(pay_url)
            assert provider.call_count == 2

            page.go_back()
            expect(button).to_be_enabled()
            expect(status).to_be_empty()
            page.go_forward()
            expect(page).to_have_url(pay_url)
            assert provider.call_count == 2
        finally:
            first_invoice_can_fail.set()
            browser.close()
            app.state.rate_limiter.reset()
