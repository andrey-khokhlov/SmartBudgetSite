from html.parser import HTMLParser

import pytest

from app.core.config import settings
from app.models.product import Product
from app.models.product_price import ProductPrice

PUBLIC_BASE_URL = "https://smartbudget.neocitrix.com"
BRAND_PATH = "/static/img/brand"
ICONS = [
    {"rel": "icon", "href": "/favicon.ico", "type": "image/vnd.microsoft.icon"},
    {
        "rel": "icon",
        "href": f"{BRAND_PATH}/site-icon-192.png",
        "type": "image/png",
        "sizes": "192x192",
    },
    {
        "rel": "icon",
        "href": f"{BRAND_PATH}/site-icon-512.png",
        "type": "image/png",
        "sizes": "512x512",
    },
    {
        "rel": "icon",
        "href": f"{BRAND_PATH}/favicon.svg",
        "type": "image/svg+xml",
        "sizes": "any",
    },
    {
        "rel": "apple-touch-icon",
        "href": f"{BRAND_PATH}/apple-touch-icon.png",
        "sizes": "180x180",
    },
]


class HeadMetadata(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.in_head = False
        self.icons = []
        self.canonicals = []
        self.alternates = []
        self.social = {}
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == "head":
            self.in_head = True
        if not self.in_head:
            return
        attributes = dict(attrs)
        if tag == "link" and attributes.get("rel") in ("icon", "apple-touch-icon"):
            self.icons.append(attributes)
        if tag == "link" and attributes.get("rel") == "canonical":
            self.canonicals.append(attributes["href"])
        if tag == "link" and attributes.get("rel") == "alternate":
            self.alternates.append(attributes)
        if tag == "meta":
            key = attributes.get("property") or attributes.get("name", "")
            if key.startswith(("og:", "twitter:")):
                assert key not in self.social
                self.social[key] = attributes["content"]

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False


@pytest.fixture
def public_base_url(monkeypatch):
    monkeypatch.setattr(settings, "PUBLIC_BASE_URL", PUBLIC_BASE_URL)


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_public_head_declares_only_the_approved_icons(client, lang):
    response = client.get("/about", params={"lang": lang})

    assert response.status_code == 200
    assert HeadMetadata(response.text).icons == ICONS


@pytest.mark.parametrize(
    ("path", "mime_type", "signature"),
    [
        ("/favicon.ico", "image/vnd.microsoft.icon", b"\x00\x00\x01\x00"),
        (f"{BRAND_PATH}/favicon.svg", "image/svg+xml", b"<svg"),
        (f"{BRAND_PATH}/apple-touch-icon.png", "image/png", b"\x89PNG\r\n\x1a\n"),
        (f"{BRAND_PATH}/site-icon-192.png", "image/png", b"\x89PNG\r\n\x1a\n"),
        (f"{BRAND_PATH}/site-icon-512.png", "image/png", b"\x89PNG\r\n\x1a\n"),
        (f"{BRAND_PATH}/og-image.png", "image/png", b"\x89PNG\r\n\x1a\n"),
    ],
)
def test_brand_asset_serves_the_expected_image_type(client, path, mime_type, signature):
    response = client.get(path)

    assert response.status_code == 200
    assert response.headers["content-type"] == mime_type
    assert response.content.startswith(signature)
    if path.endswith("/og-image.png"):
        assert int.from_bytes(response.content[16:20], "big") == 1200
        assert int.from_bytes(response.content[20:24], "big") == 630


def test_conventional_favicon_supports_head(client):
    response = client.head("/favicon.ico")

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/vnd.microsoft.icon"
    assert int(response.headers["content-length"]) > 0
    assert response.content == b""


@pytest.mark.parametrize(
    ("path", "lang", "title", "description_start"),
    [
        ("/", "en", "Products · SmartBudget", "Thoughtfully designed products"),
        ("/", "ru", "Продукты · SmartBudget", "Продуманные продукты"),
        ("/about", "en", "About Me · SmartBudget", "I develop SmartBudget"),
        ("/about", "ru", "Обо мне · SmartBudget", "Развиваю SmartBudget"),
        ("/faq", "en", "Frequently Asked Questions", "Answers to common questions"),
        ("/faq", "ru", "Частые вопросы", "Ответы на частые вопросы"),
    ],
)
def test_localized_social_metadata_uses_configured_urls(
    client, public_base_url, path, lang, title, description_start
):
    response = client.get(
        path,
        params={"lang": lang, "source": "do-not-share"},
        headers={
            "Host": "request.example.test",
            "Forwarded": "host=forwarded.example.test;proto=http",
            "X-Forwarded-Host": "proxy.example.test",
        },
    )
    assert response.status_code == 200
    metadata = HeadMetadata(response.text)
    social = metadata.social
    if path == "/":
        page_url = (
            f"{PUBLIC_BASE_URL}/?lang=ru"
            if lang == "ru"
            else f"{PUBLIC_BASE_URL}/"
        )
    else:
        page_url = f"{PUBLIC_BASE_URL}{path}?lang={lang}"
    has_canonical = path in ("/", "/about")
    assert metadata.canonicals == ([page_url] if has_canonical else [])
    expected_alternates = (
        [
            {
                "rel": "alternate",
                "hreflang": "en",
                "href": f"{PUBLIC_BASE_URL}/",
            },
            {
                "rel": "alternate",
                "hreflang": "ru",
                "href": f"{PUBLIC_BASE_URL}/?lang=ru",
            },
        ]
        if path == "/"
        else []
    )
    assert metadata.alternates == expected_alternates

    description = social["og:description"]
    assert description.startswith(description_start)
    alt = "SmartBudget. Take control of your finances. Plan, Track, Analyze."
    image = f"{PUBLIC_BASE_URL}{BRAND_PATH}/og-image.png"
    assert social == {
        "og:title": title,
        "og:description": description,
        "og:type": "website",
        "og:url": page_url,
        "og:site_name": "SmartBudget",
        "og:image": image,
        "og:image:width": "1200",
        "og:image:height": "630",
        "og:image:alt": alt,
        "twitter:card": "summary_large_image",
        "twitter:title": title,
        "twitter:description": description,
        "twitter:image": image,
        "twitter:image:alt": alt,
        **({"twitter:url": page_url} if has_canonical else {}),
    }


def test_catalogue_canonical_tracks_cookie_resolved_language(
    client, public_base_url
):
    client.cookies.set("sb_lang", "ru")
    response = client.get("/")

    assert response.status_code == 200
    metadata = HeadMetadata(response.text)
    assert metadata.canonicals == [f"{PUBLIC_BASE_URL}/?lang=ru"]
    assert metadata.social["og:url"] == f"{PUBLIC_BASE_URL}/?lang=ru"
    assert [
        (link["hreflang"], link["href"]) for link in metadata.alternates
    ] == [
        ("en", f"{PUBLIC_BASE_URL}/"),
        ("ru", f"{PUBLIC_BASE_URL}/?lang=ru"),
    ]


def test_social_metadata_is_omitted_without_a_configured_public_base(
    client, monkeypatch
):
    monkeypatch.setattr(settings, "PUBLIC_BASE_URL", None)
    response = client.get("/about", headers={"Host": "request.example.test"})

    assert response.status_code == 200
    metadata = HeadMetadata(response.text)
    assert metadata.social == {}
    assert metadata.canonicals == []


@pytest.mark.parametrize(
    ("path", "status", "cache_control", "referrer_policy"),
    [
        ("/admin/login", 200, None, None),
        ("/admin/products", 403, None, None),
        ("/download/missing-token", 404, "private, no-store, max-age=0", "no-referrer"),
        (
            "/consultation/book/missing-token",
            404,
            "private, no-store, max-age=0",
            "no-referrer",
        ),
        ("/payment/result?invoiceId=placeholder", 200, "no-store", "no-referrer"),
        ("/refund-request/received", 200, "no-store", None),
        (
            "/feedback?message_type=purchase_or_download_issue&support_reference=DL-ABCDEFGH",
            200,
            None,
            None,
        ),
    ],
)
def test_nonpublic_pages_omit_social_metadata_and_keep_response_protections(
    client, public_base_url, path, status, cache_control, referrer_policy
):
    response = client.get(path)

    assert response.status_code == status
    assert HeadMetadata(response.text).social == {}
    if cache_control:
        assert response.headers["cache-control"] == cache_control
    if referrer_policy:
        assert response.headers["referrer-policy"] == referrer_policy


def test_product_selection_is_shareable_but_checkout_is_not(
    client, db_session, public_base_url
):
    product = Product(
        family_slug="smartbudget",
        slug="smartbudget-int-standard",
        name="SmartBudget",
        edition="Standard",
        archive_path="",
        status="in_sale",
    )
    db_session.add(product)
    db_session.flush()
    db_session.add(ProductPrice(product_id=product.id, currency_code="EUR", amount=35))
    db_session.commit()

    selection = client.get("/products/smartbudget/buy?lang=ru")
    checkout = client.get(f"/checkout/{product.slug}?currency=EUR&lang=ru")

    assert selection.status_code == checkout.status_code == 200
    assert (
        HeadMetadata(selection.text).social["og:title"] == "Выберите версию SmartBudget"
    )
    assert HeadMetadata(checkout.text).social == {}
