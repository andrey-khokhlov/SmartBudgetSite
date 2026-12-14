from datetime import UTC, datetime, timedelta
from unittest.mock import Mock

import pytest
from playwright.sync_api import expect, sync_playwright
from starlette.responses import Response
from starlette.routing import Route

from app.core.db import Base
from app.main import app
from app.models.download_entitlement import DownloadEntitlement
from browser_tests.test_feedback_form import _running_app
from tests.services.test_consultation_entitlement_service import create_test_consultation_entitlement
from tests.web.test_download_routes import create_download


@pytest.mark.browser
@pytest.mark.parametrize("script_enabled", [True, False])
def test_booking_expiry_uses_shared_timezone_presentation(review_sessions, script_enabled):
    expiry = datetime(2030, 3, 10, 12, tzinfo=UTC)
    with review_sessions() as db:
        Base.metadata.create_all(db.get_bind())
        entitlement = create_test_consultation_entitlement(db)
        entitlement.expires_at = expiry
        db.commit()
        token = entitlement.booking_token

    with _running_app() as base_url, sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chromium")
        try:
            page = browser.new_page(java_script_enabled=script_enabled, timezone_id="Asia/Kolkata")
            page.goto(f"{base_url}/consultation/book/{token}?lang=ru")
            expect(page.locator(".consultation-status")).to_have_text("Доступна")
            timestamp = page.locator("#consultation-expiry")
            expect(timestamp).to_have_attribute("datetime", expiry.isoformat(timespec="milliseconds"))
            if script_enabled:
                expect(timestamp).to_contain_text("17:30:00")
                expect(timestamp).to_contain_text("+05:30")
            else:
                expect(timestamp).to_have_text("10.03.2030 12:00:00 UTC")
        finally:
            browser.close()
            app.state.rate_limiter.reset()


@pytest.mark.browser
@pytest.mark.parametrize(
    ("zone", "lang", "month", "day", "local_time", "offset"),
    [
        ("Asia/Kolkata", "ru", 3, 9, "17:30:00", "+05:30"),
        ("America/New_York", "en", 3, 9, "07:00:00", "-05:00"),
        ("America/New_York", "en", 3, 10, "08:00:00", "-04:00"),
        ("Asia/Tokyo", "en", 3, 10, "21:00:00", "+09:00"),
    ],
)
def test_expiry_uses_browser_zone(
    review_sessions, zone, lang, month, day, local_time, offset
):
    expiry = datetime(2030, month, day, 12, tzinfo=UTC)
    with review_sessions() as db:
        Base.metadata.create_all(db.get_bind())
        entitlement, _ = create_download(db)
        entitlement.expires_at = expiry
        db.commit()
        token = entitlement.download_token

    try:
        with _running_app() as base_url, sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel="chromium")
            page = browser.new_page(timezone_id=zone)
            page.goto(f"{base_url}/download/{token}?lang={lang}")
            timestamp = page.locator("#download-expiry")
            expect(timestamp).to_have_attribute(
                "datetime", expiry.isoformat(timespec="milliseconds")
            )
            expect(timestamp).to_contain_text(local_time)
            expect(timestamp).to_contain_text(offset.replace("-", "−") if lang == "ru" else offset)
            browser_zone = page.evaluate("Intl.DateTimeFormat().resolvedOptions().timeZone")
            expect(timestamp).to_contain_text(browser_zone)
            page.wait_for_load_state("networkidle")
            browser.close()
    finally:
        app.state.rate_limiter.reset()


@pytest.mark.browser
@pytest.mark.parametrize("lang", ["en", "ru"])
def test_utc_fallback_and_download_without_javascript(review_sessions, monkeypatch, lang):
    with review_sessions() as db:
        Base.metadata.create_all(db.get_bind())
        entitlement, _ = create_download(db)
        token = entitlement.download_token
        expiry = entitlement.expires_at

    class FakeStorage:
        def generate_signed_get_url(self, **kwargs):
            return "https://r2.example/download"

    monkeypatch.setattr("app.web.routes.R2StorageService", FakeStorage)

    try:
        with _running_app() as base_url, sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel="chromium")
            page = browser.new_page(java_script_enabled=False, timezone_id="Asia/Kolkata")
            page.route("https://r2.example/download", lambda route: route.fulfill(body="file"))
            page.goto(f"{base_url}/download/{token}?lang={lang}")
            expect(page.locator("#download-expiry")).to_have_text(
                expiry.strftime("%d.%m.%Y %H:%M:%S UTC")
            )
            label = (
                "Report a download problem"
                if lang == "en"
                else "Сообщить о проблеме со скачиванием"
            )
            support = page.locator(
                ".download-card > .download-details + form + "
                ".download-security-note + .download-support:last-child"
            ).get_by_role("link", name=label, exact=True)
            expect(support).to_be_visible()
            page.locator(".download-button").click()
            expect(page).to_have_url("https://r2.example/download")
            page.wait_for_load_state("networkidle")
            browser.close()
    finally:
        app.state.rate_limiter.reset()


@pytest.mark.browser
@pytest.mark.parametrize(
    ("lang", "message", "expiry_message", "support_label"),
    [
        (
            "en",
            "Download requested. Check your browser’s downloads.",
            "This secure download link has expired.",
            "Report a download problem",
        ),
        (
            "ru",
            "Запрос на скачивание отправлен. Проверьте раздел загрузок в браузере.",
            "Срок действия ссылки для защищённого скачивания истёк.",
            "Сообщить о проблеме со скачиванием",
        ),
    ],
)
def test_download_feedback_allows_repeat_download_and_preserves_expiry(
    review_sessions, monkeypatch, lang, message, expiry_message, support_label
):
    with review_sessions() as db:
        Base.metadata.create_all(db.get_bind())
        entitlement, _ = create_download(db)
        token = entitlement.download_token
        entitlement_id = entitlement.id

    async def attachment_file(request):
        return Response(
            "mocked file",
            media_type="application/zip",
            headers={"Content-Disposition": 'attachment; filename="SmartBudget.zip"'},
        )

    file_path = "/test-download-file"
    monkeypatch.setattr(
        app.router, "routes", [*app.router.routes, Route(file_path, attachment_file)]
    )
    storage = Mock()
    monkeypatch.setattr("app.web.routes.R2StorageService", lambda: storage)
    app.state.rate_limiter.reset()

    with _running_app() as base_url, sync_playwright() as playwright:
        storage.generate_signed_get_url.return_value = base_url + file_path
        browser = playwright.chromium.launch(channel="chromium")
        try:
            page = browser.new_page()
            download_url = f"{base_url}/download/{token}?lang={lang}"
            page.goto(download_url)
            status = page.locator("[data-download-form]").get_by_role("status")
            button = page.locator(".download-button")
            expect(status).to_be_empty()

            for _ in range(2):
                with page.expect_download() as attachment:
                    button.click()
                    expect(status).to_have_text(message)
                assert attachment.value.suggested_filename == "SmartBudget.zip"
                expect(button).to_be_enabled()
                expect(page).to_have_url(download_url)
            assert storage.generate_signed_get_url.call_count == 2

            with review_sessions.begin() as db:
                entitlement = db.get(DownloadEntitlement, entitlement_id)
                entitlement.expires_at = datetime.now(UTC) - timedelta(seconds=1)

            with page.expect_navigation() as expiry:
                button.click()
            assert expiry.value.status == 403
            expect(page.locator(".download-error")).to_have_text(expiry_message)
            expect(page.get_by_role("link", name=support_label)).to_be_visible()
            expect(button).to_have_count(0)
            assert storage.generate_signed_get_url.call_count == 2
        finally:
            browser.close()
            app.state.rate_limiter.reset()
