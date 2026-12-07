from datetime import UTC, datetime, timedelta
from decimal import Decimal
from html import unescape

import pytest

from app.models.download_entitlement import (
    DownloadEntitlement,
    DownloadEntitlementStatus,
)
from app.models.enums import PaymentStatus, SaleItemType
from app.models.feedback import FeedbackMessage
from app.models.product import Product
from app.models.product_release import ProductRelease
from app.models.sale import Sale
from app.models.sale_item import SaleItem

PRODUCT_ID_SENTINEL = 910001
RELEASE_ID_SENTINEL = 910002
SALE_ID_SENTINEL = 910003
SALE_ITEM_ID_SENTINEL = 910004
ENTITLEMENT_ID_SENTINEL = 910005
DOWNLOAD_TOKEN_SENTINEL = "download-token-must-never-render"
STORAGE_KEY_SENTINEL = "storage-key-must-never-render"
SIGNED_URL_SENTINEL = "https://signed.example/signed-url-must-never-render"
PAYMENT_PROVIDER_SENTINEL = "payment-provider-must-never-render"
PAYMENT_ID_SENTINEL = "payment-id-must-never-render"


def create_prefill_download(db_session):
    product = Product(
        id=PRODUCT_ID_SENTINEL,
        family_slug="smartbudget",
        slug="smartbudget-feedback-prefill-test",
        name="SmartBudget Prefill",
        edition="Standard",
        archive_path=SIGNED_URL_SENTINEL,
        status="in_sale",
    )
    db_session.add(product)
    db_session.flush()
    release = ProductRelease(
        id=RELEASE_ID_SENTINEL,
        product_id=product.id,
        version="4.2.0",
        storage_provider="cloudflare_r2",
        storage_key=STORAGE_KEY_SENTINEL,
        original_filename="SmartBudget_4.2.0.zip",
        is_active=True,
    )
    db_session.add(release)
    db_session.flush()
    sale = Sale(
        id=SALE_ID_SENTINEL,
        product_id=product.id,
        customer_email="prefill-customer@example.com",
        amount=Decimal("49.00"),
        currency="EUR",
        payment_provider=PAYMENT_PROVIDER_SENTINEL,
        payment_status=PaymentStatus.PAID,
        external_payment_id=PAYMENT_ID_SENTINEL,
        created_at=datetime(2026, 7, 18, tzinfo=UTC),
    )
    db_session.add(sale)
    db_session.flush()
    sale_item = SaleItem(
        id=SALE_ITEM_ID_SENTINEL,
        sale_id=sale.id,
        item_type=SaleItemType.PRODUCT,
        product_id=product.id,
        product_release_id=release.id,
        item_name="SmartBudget Prefill Standard",
        currency_code="EUR",
        amount=Decimal("49.00"),
        quantity=1,
    )
    db_session.add(sale_item)
    db_session.flush()
    entitlement = DownloadEntitlement(
        id=ENTITLEMENT_ID_SENTINEL,
        sale_item_id=sale_item.id,
        release_id=release.id,
        download_token=DOWNLOAD_TOKEN_SENTINEL,
        support_reference="DL-ABCDEFGH",
        status=DownloadEntitlementStatus.AVAILABLE.value,
        expires_at=datetime.now(UTC) + timedelta(hours=12),
        attempt_count=0,
    )
    db_session.add(entitlement)
    db_session.commit()
    return entitlement, release, sale


@pytest.mark.parametrize(
    (
        "lang",
        "expected_type",
        "expected_subject",
        "expected_intro",
        "expected_date",
        "expected_details_prompt",
    ),
    [
        (
            "en",
            "Product delivery or download issue",
            "Help with downloading SmartBudget Prefill (Standard)",
            "I need help downloading SmartBudget Prefill (Standard).",
            "Purchase date: 2026-07-18",
            "Additional details (optional):",
        ),
        (
            "ru",
            "Проблема с получением или скачиванием продукта",
            "Помощь со скачиванием SmartBudget Prefill (Standard)",
            "Мне нужна помощь со скачиванием SmartBudget Prefill (Standard).",
            "Дата покупки: 18.07.2026",
            "Дополнительное описание проблемы (необязательно):",
        ),
    ],
)
def test_feedback_get_prefills_existing_download_support_context(
    client,
    db_session,
    lang,
    expected_type,
    expected_subject,
    expected_intro,
    expected_date,
    expected_details_prompt,
):
    entitlement, _, _ = create_prefill_download(db_session)

    response = client.get(
        "/feedback",
        params={
            "lang": lang,
            "message_type": "download_issue",
            "support_reference": entitlement.support_reference,
        },
    )

    assert response.status_code == 200
    assert response.headers["cache-control"] == "private, no-store"
    assert response.headers["referrer-policy"] == "no-referrer"
    assert expected_type in response.text
    assert 'value="download_issue" selected' in response.text
    assert (
        'id="email" name="email" value="prefill-customer@example.com" '
        'aria-describedby="email-hint" readonly'
    ) in response.text
    hint = (
        "This email address is associated with your purchase. "
        "Support will use it to contact you about the issue."
        if lang == "en"
        else "Этот адрес электронной почты связан с вашей покупкой. "
        "Служба поддержки использует его, чтобы связаться с вами по этому вопросу."
    )
    assert hint in response.text
    fallback = (
        "Contact support using another email address"
        if lang == "en"
        else "Связаться с поддержкой с другого адреса электронной почты"
    )
    assert (
        f'/feedback?message_type=download_issue&amp;lang={lang}">{fallback}</a>'
        in response.text
    )
    assert f'value="{entitlement.support_reference}"' in response.text
    assert 'name="support_reference"' in response.text
    assert "readonly" in response.text
    assert expected_subject in response.text
    assert expected_intro in response.text
    assert "SmartBudget Prefill (Standard)" in response.text
    assert "4.2.0" in response.text
    assert expected_date in response.text
    assert f"{expected_details_prompt}</textarea>" in response.text
    assert db_session.query(FeedbackMessage).count() == 0


@pytest.mark.parametrize(
    "support_reference",
    [
        "DL-JKMNPQRS",
        "DL-ABCD0O1I",
        "PAY-ABCDEFGH",
    ],
)
def test_feedback_get_safely_ignores_unknown_malformed_or_unsupported_reference(
    client,
    db_session,
    support_reference,
):
    create_prefill_download(db_session)

    response = client.get(
        "/feedback",
        params={
            "message_type": "download_issue",
            "support_reference": support_reference,
        },
    )

    assert response.status_code == 200
    assert 'value="download_issue" selected' in response.text
    assert "prefill-customer@example.com" not in response.text
    assert "SmartBudget Prefill" not in response.text
    assert support_reference not in response.text
    assert 'name="support_reference"' not in response.text
    assert 'id="email" name="email" value=""' in response.text
    assert "readonly" not in response.text


def test_feedback_get_with_incomplete_purchase_keeps_ordinary_support(
    client, db_session
):
    entitlement, _, sale = create_prefill_download(db_session)
    sale.customer_email = ""
    db_session.commit()

    response = client.get(
        "/feedback",
        params={
            "message_type": "download_issue",
            "support_reference": entitlement.support_reference,
        },
    )

    assert response.status_code == 200
    assert 'id="email" name="email" value=""' in response.text
    assert "readonly" not in response.text
    assert "SmartBudget Prefill" not in response.text
    assert 'name="support_reference"' not in response.text


@pytest.mark.parametrize(
    ("include_reference", "submitted_email"),
    [(True, None), (True, "alternate@example.com"), (False, "alternate@example.com")],
)
def test_feedback_submission_uses_purchase_email_only_with_resolved_reference(
    client, db_session, include_reference, submitted_email
):
    entitlement, _, sale = create_prefill_download(db_session)
    fields = {
        "message_type": "download_issue",
        "subject": "Edited download subject",
        "message": "Edited description of the download problem.",
    }
    if include_reference:
        fields["support_reference"] = entitlement.support_reference
    if submitted_email is not None:
        fields["email"] = submitted_email

    response = client.post("/v1/feedback", data=fields)

    assert response.status_code == 200
    feedback = db_session.get(FeedbackMessage, response.json()["id"])
    assert feedback.email == (
        sale.customer_email if include_reference else submitted_email
    )
    assert feedback.support_reference == (
        entitlement.support_reference if include_reference else None
    )
    assert feedback.subject == fields["subject"]
    assert feedback.message == fields["message"]


def test_feedback_get_without_reference_preserves_normal_form(client):
    response = client.get("/feedback")

    assert response.status_code == 200
    assert 'value="download_issue" selected' not in response.text
    assert 'name="support_reference"' not in response.text
    assert 'id="email" name="email" value=""' in response.text
    assert (
        'id="subject" name="subject" maxlength="200" disabled value=""' in response.text
    )
    assert (
        'id="message" name="message" disabled maxlength="2000"></textarea>'
        in response.text
    )


def test_feedback_prefill_render_does_not_expose_secrets_or_internal_ids(
    client,
    db_session,
):
    entitlement, release, sale = create_prefill_download(db_session)

    response = client.get(
        "/feedback",
        params={
            "message_type": "download_issue",
            "support_reference": entitlement.support_reference,
        },
    )

    assert response.status_code == 200
    assert DOWNLOAD_TOKEN_SENTINEL not in response.text
    assert STORAGE_KEY_SENTINEL not in response.text
    assert SIGNED_URL_SENTINEL not in response.text
    assert PAYMENT_PROVIDER_SENTINEL not in response.text
    assert PAYMENT_ID_SENTINEL not in response.text
    assert str(PRODUCT_ID_SENTINEL) not in response.text
    assert str(RELEASE_ID_SENTINEL) not in response.text
    assert str(SALE_ID_SENTINEL) not in response.text
    assert str(SALE_ITEM_ID_SENTINEL) not in response.text
    assert str(ENTITLEMENT_ID_SENTINEL) not in response.text
    assert "sale_id" not in response.text
    assert "entitlement_id" not in response.text


@pytest.mark.parametrize(
    "message_type", ["product_feedback", "purchase_issue", "purchase_support"]
)
def test_other_topics_do_not_resolve_or_propagate_download_context(
    client, db_session, monkeypatch, message_type
):
    entitlement, _, sale = create_prefill_download(db_session)

    def reject_lookup(*args):
        pytest.fail("Only download support prefill can resolve a download reference")

    monkeypatch.setattr(
        "app.web.routes.get_download_feedback_prefill_context", reject_lookup
    )
    response = client.get(
        "/feedback",
        params={
            "message_type": message_type,
            "support_reference": entitlement.support_reference,
            "lang": "ru",
        },
    )

    assert response.status_code == 200
    assert f'value="{message_type}" selected' in response.text
    assert f"?message_type={message_type}&amp;lang=en" in response.text
    assert entitlement.support_reference not in response.text
    assert sale.customer_email not in response.text
    assert 'name="support_reference"' not in response.text


@pytest.mark.parametrize(
    "message_type", ["<script>alert(1)</script>", "site_issue", "general_question"]
)
def test_feedback_get_ignores_invalid_prefill_values(client, message_type):
    response = client.get(
        "/feedback",
        params={
            "message_type": message_type,
            "support_reference": "/download/private-token",
        },
    )

    assert response.status_code == 200
    assert 'value="" disabled selected' in response.text
    assert "<script>alert(1)</script>" not in response.text
    assert "/download/private-token" not in response.text
    assert 'name="support_reference"' not in response.text


@pytest.mark.parametrize(
    "message_type", ["purchase_issue", "purchase_support", "download_issue"]
)
def test_feedback_url_does_not_lookup_purchase_reference(
    client, db_session, message_type
):
    _, _, sale = create_prefill_download(db_session)
    response = client.get(
        "/feedback",
        params={"message_type": message_type, "support_reference": sale.sale_reference},
    )

    assert response.status_code == 200
    assert f'value="{message_type}" selected data-guidance=' in response.text
    assert (
        'id="email" name="email" value="" aria-describedby="email-hint" required'
        in response.text
    )
    assert "readonly" not in response.text
    assert sale.sale_reference not in response.text
    assert sale.customer_email not in response.text
    assert "SmartBudget Prefill" not in response.text


def test_retired_category_never_prefills_download(client, db_session):
    entitlement, _, sale = create_prefill_download(db_session)
    response = client.get(
        "/feedback",
        params={
            "message_type": "purchase_or_download_issue",
            "support_reference": entitlement.support_reference,
        },
    )

    assert response.status_code == 200
    assert 'value="" disabled selected' in response.text
    assert 'value="purchase_or_download_issue"' not in response.text
    assert entitlement.support_reference not in response.text
    assert sale.customer_email not in response.text


def test_manual_download_reference_does_not_supply_purchase_email(client, db_session):
    entitlement, _, _ = create_prefill_download(db_session)
    response = client.post(
        "/v1/feedback",
        data={
            "message_type": "download_issue",
            "subject": "Download problem",
            "message": "The download page says that my access is unavailable.",
            "purchase_reference": entitlement.support_reference,
        },
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid purchase reference"}
    assert db_session.query(FeedbackMessage).count() == 0


def test_download_support_rejects_both_reference_fields(client, db_session):
    entitlement, _, sale = create_prefill_download(db_session)
    response = client.post(
        "/v1/feedback",
        data={
            "message_type": "download_issue",
            "subject": "Download problem",
            "message": "The download page says that my access is unavailable.",
            "email": "contact@example.com",
            "purchase_reference": sale.sale_reference,
            "support_reference": entitlement.support_reference,
        },
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid purchase reference"}
    assert db_session.query(FeedbackMessage).count() == 0


def test_feedback_form_uses_one_email_field_for_private_feedback(client):
    response = client.get("/feedback?message_type=download_issue")

    assert response.status_code == 200
    assert 'id="email" name="email"' in response.text
    assert 'name="contact_email"' not in response.text


@pytest.mark.parametrize(
    ("lang", "invalid_file_message"),
    [
        ("en", "Invalid file type selected"),
        ("ru", "Выбран недопустимый тип файла"),
    ],
)
def test_feedback_form_renders_localized_accessible_status_contract(
    client,
    lang,
    invalid_file_message,
):
    response = client.get("/feedback", params={"lang": lang})

    assert response.status_code == 200
    assert 'id="email"' in response.text
    assert 'aria-describedby="email-hint"' in response.text
    assert 'id="purchase-status"' in response.text
    assert 'id="feedback-status"' in response.text
    assert 'id="selectedFilesText"' in response.text
    assert response.text.count('role="status"') == 3
    assert response.text.count('aria-atomic="true"') == 3
    assert "aria-live" not in response.text
    assert 'role="alert"' not in response.text
    assert 'aria-describedby="attachments-hint selectedFilesText"' in response.text
    assert f'invalidFileType: "{invalid_file_message}"' in response.text
    assert "feedback.js?v=11" in response.text
    html = unescape(response.text)
    placeholder, review, general, guidance = {
        "en": (
            "Select a topic",
            "SmartBudget review (customers only)",
            "General question",
            "After submitting your message, you'll see a confirmation. If a reply is needed, we'll contact you at the email address provided.",
        ),
        "ru": (
            "Выберите тему обращения",
            "Отзыв о SmartBudget (для покупателей)",
            "Общий вопрос",
            "После отправки обращения вы увидите подтверждение. Если потребуется ответ, мы свяжемся с вами по указанному email.",
        ),
    }[lang]
    assert f'<option value="" disabled selected>{placeholder}</option>' in html
    assert (
        'id="message_type" name="message_type" aria-describedby="topic-guidance" required'
        in html
    )
    assert '<option value="site_issue" selected' not in html
    assert f'<option value="product_feedback">{review}</option>' in html
    assert f'<option value="general_question">{general}</option>' in html
    assert guidance in html
    assert html.count('type="submit"') == 1
    assert 'accept=".png,.jpg,.jpeg,.webp,.pdf"' in html
    assert (
        "up to 20 MB each, max 5 files"
        if lang == "en"
        else "до 20 МБ каждый, максимум 5 файлов"
    ) in html
