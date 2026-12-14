from decimal import Decimal
from urllib.parse import parse_qs, urlsplit

import pytest
from playwright.sync_api import expect, sync_playwright

from app.core.config import settings
from app.core.db import Base
from app.main import app
from app.models.product import Product
from app.models.product_price import ProductPrice
from app.models.sale import Sale
from app.models.service_addon import ServiceAddon
from browser_tests.test_feedback_form import _running_app


@pytest.mark.browser
@pytest.mark.parametrize(
    ("lang", "pending_title", "paid_title"),
    [
        ("en", "Payment is being verified", "Payment confirmed"),
        ("ru", "Платёж проверяется", "Оплата подтверждена"),
    ],
)
def test_browser_return_refresh_reads_current_payment_status(
    review_sessions, lang, pending_title, paid_title
):
    invoice_id = "3fa85f64-5717-4562-b3fc-2c963f66afa6"
    with review_sessions.begin() as db:
        Base.metadata.create_all(db.get_bind())
        sale = Sale(
            customer_email="browser-return-private@example.test",
            amount=Decimal("39.00"),
            currency="EUR",
            payment_provider="lava_top",
            payment_status="pending",
            external_payment_id=invoice_id,
        )
        db.add(sale)
        db.flush()
        sale_id = sale.id

    with _running_app() as base_url, sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, channel="chromium")
        try:
            page = browser.new_page(viewport={"width": 390, "height": 900})
            response = page.goto(
                f"{base_url}/payment/result?invoiceId={invoice_id}&status=success&lang={lang}"
            )
            assert response is not None and response.ok
            assert response.headers["cache-control"] == "no-store"
            assert response.headers["referrer-policy"] == "no-referrer"
            expect(page.get_by_role("heading", name=pending_title)).to_be_visible()
            expect(page.locator("svg.payment-result-icon--pending")).to_be_visible()
            alternate = "ru" if lang == "en" else "en"
            expect(page.locator(".language-switch a")).to_have_attribute(
                "href", f"?lang={alternate}"
            )

            with review_sessions.begin() as db:
                db.get(Sale, sale_id).payment_status = "paid"

            page.reload()
            expect(page.get_by_role("heading", name=paid_title)).to_be_visible()
            expect(page.locator("svg.payment-result-icon--paid")).to_be_visible()
            assert invoice_id not in page.content()
            assert "browser-return-private@example.test" not in page.content()
        finally:
            browser.close()


@pytest.mark.browser
@pytest.mark.usefixtures("checkout_legal_pages")
@pytest.mark.parametrize("width", [1280, 390])
@pytest.mark.parametrize(
    "lang,package,currency,total",
    [
        ("en", "int", "EUR", "118.00 EUR"),
        ("ru", "ru", "RUB", "6 890,00 RUB"),
    ],
)
def test_localized_buy_checkout_and_review_navigation(
    monkeypatch,
    tmp_path,
    review_sessions,
    width,
    lang,
    package,
    currency,
    total,
):
    monkeypatch.setattr(settings, "BUNDLE_CHECKOUT_ENABLED", True)
    with review_sessions() as db:
        Base.metadata.create_all(db.get_bind())
        for edition, code, amount, addon_amount in (
            ("ru", "RUB", "2990.00", "3900.00"),
            ("int", "EUR", "49.00", "69.00"),
        ):
            product = Product(
                family_slug="smartbudget",
                slug=f"smartbudget-{edition}-standard",
                name="SmartBudget",
                edition="Standard",
                archive_path="",
                status="in_sale",
            )
            db.add(product)
            db.flush()
            db.add_all(
                [
                    ProductPrice(
                        product_id=product.id,
                        currency_code=code,
                        amount=Decimal(amount),
                    ),
                    ServiceAddon(
                        code=f"consultation-{edition}",
                        name="Consultation",
                        service_type="consultation",
                        usage_type="addon",
                        family_slug="smartbudget",
                        package_code=edition.upper(),
                        currency_code=code,
                        amount=Decimal(addon_amount),
                        is_active=True,
                    ),
                ]
            )
        db.commit()

    errors = []
    try:
        with _running_app() as base_url, sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True, channel="chromium")
            page = browser.new_page(viewport={"width": width, "height": 900})
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on(
                "console",
                lambda message: (
                    errors.append(message.text) if message.type == "error" else None
                ),
            )
            page.route("**/favicon.ico", lambda route: route.fulfill(status=204))
            opposite = "ru" if lang == "en" else "en"
            page.goto(f"{base_url}/products/smartbudget?lang={opposite}")
            page.goto(f"{base_url}/products/smartbudget/buy?lang={lang}")
            cards = page.locator(".product-card")
            expect(cards).to_have_count(2)
            expect(
                page.locator(".product-badge, .product-card.recommended")
            ).to_have_count(0)
            languages = (
                ("Русский", "Английский") if lang == "ru" else ("Russian", "English")
            )
            for label in languages:
                expect(cards.get_by_text(label, exact=True)).to_be_visible()
            assert page.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth"
            )
            compatibility = page.locator(".purchase-compatibility")
            expect(compatibility.get_by_role("heading")).to_be_visible()
            expect(compatibility.locator("a")).to_have_count(0)
            paragraphs = compatibility.locator("p")
            expect(paragraphs).to_have_count(4)
            expect(paragraphs.nth(2).locator("strong")).to_be_visible()
            for paragraph in paragraphs.all():
                expect(paragraph).to_be_visible()
            assert paragraphs.evaluate_all(
                """elements => elements.slice(1).every((element, i) =>
                    element.getBoundingClientRect().top > elements[i].getBoundingClientRect().bottom
                )"""
            )
            page.screenshot(path=str(tmp_path / "buy.png"), full_page=True)
            checkout_path = f"/checkout/smartbudget-{package}-standard"
            link = page.locator(f'.checkout-link[data-base-url^="{checkout_path}?"]')
            selected_card = cards.filter(has=link)
            link.click()
            expect(page.locator('input[name="consultation"]')).to_have_value("0")
            expect(compatibility.get_by_role("heading")).to_be_visible()
            expect(compatibility.locator("a")).to_have_count(0)
            expect(paragraphs).to_have_count(4)
            expect(paragraphs.nth(2).locator("strong")).to_be_visible()
            for paragraph in paragraphs.all():
                expect(paragraph).to_be_visible()
            expect(page.locator(".checkout-row--price")).to_have_count(1)
            expect(page.locator("#checkout-delivery")).not_to_contain_text(
                "Если вы приобрели консультацию"
                if lang == "ru"
                else "If you've purchased"
            )
            expect(page.locator(".checkout-legal a")).to_have_text(
                ["Политика возвратов", "Юридическая информация"]
                if lang == "ru"
                else ["Refund Policy", "Legal Information"]
            )
            expect(page.locator(".checkout-legal + button")).to_be_enabled()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.screenshot(
                path=str(tmp_path / "product-checkout.png"), full_page=True
            )
            page.go_back()
            selected_card.locator(".product-addon__checkbox").check()
            link.click()
            expect(page.locator("html")).to_have_attribute("lang", lang)
            expect(page.locator(".checkout-title")).to_have_text(
                "Ваш заказ" if lang == "ru" else "Your order"
            )
            expect(compatibility.locator("a")).to_have_count(0)
            expect(page.locator(".checkout-total strong")).to_have_text(total)
            expect(page.locator(".checkout-summary strong")).to_have_count(1)
            expect(page.locator(".checkout-value")).to_have_count(4)
            value_weight = page.locator(".checkout-value").first.evaluate(
                "element => Number(getComputedStyle(element).fontWeight)"
            )
            total_weight = page.locator(".checkout-total strong").evaluate(
                "element => Number(getComputedStyle(element).fontWeight)"
            )
            assert total_weight > value_weight
            assert page.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth"
            )
            expect(
                page.locator('.site-nav > a[aria-current="page"]')
            ).to_have_attribute("href", "/")
            expect(page.locator(".language-switch__segment")).to_have_count(2)
            current_language = page.locator('.language-switch [aria-current="true"]')
            expect(current_language).to_have_text(lang.upper())
            assert current_language.evaluate("element => element.tagName") == "SPAN"

            page.locator("#checkout-email").fill("unsent@example.test")
            original_url = page.url
            current_language.click()
            assert page.url == original_url
            expect(page.locator("#checkout-email")).to_have_value("unsent@example.test")

            switch = page.locator(".language-switch a")
            switch.focus()
            expect(switch).to_be_focused()
            switch.press("Enter")
            expect(page.locator("html")).to_have_attribute("lang", opposite)
            assert urlsplit(page.url).path == urlsplit(original_url).path
            assert parse_qs(urlsplit(page.url).query) == {
                "currency": [currency],
                "consultation": ["1"],
                "lang": [opposite],
            }
            switched_total = "118,00 EUR" if lang == "en" else "6,890.00 RUB"
            expect(page.locator(".checkout-total strong")).to_have_text(switched_total)
            expect(page.locator(".checkout-value").nth(1)).to_have_text(
                "Английский" if lang == "en" else "Russian"
            )
            expect(page.locator('input[name="currency"]')).to_have_value(currency)
            expect(page.locator('input[name="consultation"]')).to_have_value("1")
            expect(page.locator("#checkout-email")).to_have_value("")
            assert "unsent@example.test" not in page.url
            assert page.evaluate("Object.keys(localStorage)") == []
            assert page.evaluate("Object.keys(sessionStorage)") == []
            assert {cookie["name"] for cookie in page.context.cookies()} == {"sb_lang"}
            assert page.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth"
            )

            page.locator(".language-switch a").click()
            expect(page.locator("html")).to_have_attribute("lang", lang)
            expect(page.locator(".checkout-total strong")).to_have_text(total)
            page.reload()
            expect(page.locator("html")).to_have_attribute("lang", lang)
            expect(page.locator(".checkout-total strong")).to_have_text(total)
            page.screenshot(path=str(tmp_path / "checkout.png"), full_page=True)
            # Keep the existing footer layout checks in their incomplete-config scenario.
            monkeypatch.setattr(settings, "SELLER_CONTACT_PHONE", "")
            page.goto(f"{base_url}/products/smartbudget")
            expect(page.locator(".sb-hero__reviews a")).to_have_count(0)
            page.goto(f"{base_url}/reviews")
            expect(page).to_have_url(
                f"{base_url}/reviews/smartbudget-{package}-standard?lang={lang}"
            )
            expect(page.locator("html")).to_have_attribute("lang", lang)
            page.locator(".reviews-action").click()
            expect(page).to_have_url(f"{base_url}/products/smartbudget")

            footer = page.locator("footer")
            expect(footer.get_by_role("link")).to_have_count(4)
            support_label = "Contact Support" if lang == "en" else "Написать в поддержку"
            support = footer.get_by_role("link", name=support_label)
            expect(support).to_be_visible()
            expect(support).to_have_attribute("href", "mailto:support@neocitrix.com")
            assert footer.evaluate(
                "element => element.scrollWidth <= element.clientWidth"
            )
            footer_links = footer.locator(".footer-center")
            expect(footer_links.locator(".footer-sep")).to_have_count(3)
            mobile_footer = width <= 767
            expect(support).to_have_css(
                "font-size", "13px" if mobile_footer else "14px"
            )
            expect(footer_links).to_have_css(
                "column-gap", "4px" if mobile_footer else "8px"
            )
            bounds = footer_links.locator(":scope > *").evaluate_all(
                "items => items.map(item => item.getBoundingClientRect().toJSON())"
            )
            centers = [box["y"] + box["height"] / 2 for box in bounds]
            if mobile_footer:
                for center in set(centers):
                    row = [
                        box for box, y in zip(bounds, centers) if abs(y - center) <= 1
                    ]
                    row_center = (row[0]["left"] + row[-1]["right"]) / 2
                    assert abs(row_center - width / 2) <= 1
                page.set_viewport_size({"width": 320, "height": 900})
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= window.innerWidth"
                )
                assert footer_links.evaluate(
                    "element => element.scrollWidth <= element.clientWidth"
                )
                page.set_viewport_size({"width": width, "height": 900})
            else:
                assert max(centers) - min(centers) <= 1
            support.focus()
            expect(support).to_be_focused()
            footer.get_by_role("link", name="FAQ").click()
            expect(page).to_have_url(f"{base_url}/faq")
            expect(page.locator("html")).to_have_attribute("lang", lang)
            feedback_label = "Feedback" if lang == "en" else "Обратная связь"
            footer.get_by_role("link", name=feedback_label).click()
            expect(page).to_have_url(f"{base_url}/feedback")
            expect(page.locator("html")).to_have_attribute("lang", lang)
            page.wait_for_load_state("networkidle")
            browser.close()
        assert errors == []
    finally:
        app.state.rate_limiter.reset()


@pytest.mark.browser
@pytest.mark.parametrize(("width", "lang"), [(1280, "en"), (390, "ru")])
def test_disabled_bundle_is_hidden_in_browser(
    review_sessions, monkeypatch, tmp_path, width, lang
):
    monkeypatch.setattr(settings, "BUNDLE_CHECKOUT_ENABLED", False)
    with review_sessions() as db:
        Base.metadata.create_all(db.get_bind())
        product = Product(
            family_slug="smartbudget",
            slug="smartbudget-int-standard",
            name="SmartBudget",
            edition="Standard",
            archive_path="",
            status="in_sale",
        )
        db.add(product)
        db.flush()
        db.add(ProductPrice(product_id=product.id, currency_code="EUR", amount=49))
        db.commit()

    try:
        with _running_app() as base_url, sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True, channel="chromium")
            page = browser.new_page(viewport={"width": width, "height": 900})
            page.goto(f"{base_url}/products/smartbudget?lang={lang}")
            expect(page.locator(".sb-offer__consultation")).to_have_count(0)
            page.goto(f"{base_url}/products/smartbudget/buy?lang={lang}")
            expect(page.locator(".product-addon")).to_have_count(0)
            page.screenshot(path=str(tmp_path / "buy-disabled.png"), full_page=True)
            page.locator(".checkout-link").click()
            expect(page.locator('input[name="consultation"]')).to_have_value("0")
            page.locator(".language-switch a").click()
            expect(page.locator("html")).to_have_attribute(
                "lang", "ru" if lang == "en" else "en"
            )
            expect(page.locator('input[name="consultation"]')).to_have_value("0")
            page.wait_for_load_state("networkidle")
            browser.close()
    finally:
        app.state.rate_limiter.reset()
