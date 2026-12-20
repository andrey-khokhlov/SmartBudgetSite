from datetime import date
from html import unescape
from html.parser import HTMLParser
from xml.etree import ElementTree

import pytest

from app.core.config import settings
from app.models.product import Product
from app.models.product_price import ProductPrice

PUBLIC_BASE_URL = "https://shop.example.test"
UNTRUSTED_HEADERS = {
    "Host": "request.example.test",
    "Forwarded": "host=forwarded.example.test;proto=http",
    "X-Forwarded-Host": "proxy.example.test",
}
PRIVATE_PARAMS = {
    "email": "private@example.test",
    "invoiceId": "private-invoice",
    "support_reference": "DL-ABCDEFGH",
    "token": "private-token",
    "customer_id": "123",
}
PUBLIC_PATHS = ("/", "/about", "/products/smartbudget", "/consultations", "/faq")
SELLER = "/legal/seller-information"
POLICY = "/legal/refund-policy"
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
        self.descriptions = []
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
            if key == "description":
                self.descriptions.append(attributes["content"])
            if key.startswith(("og:", "twitter:")):
                assert key not in self.social
                self.social[key] = attributes["content"]

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False


@pytest.fixture
def public_base_url(monkeypatch):
    monkeypatch.setattr(settings, "PUBLIC_BASE_URL", PUBLIC_BASE_URL)


@pytest.fixture
def published_legal_pages(monkeypatch):
    monkeypatch.setattr(settings, "SELLER_ADDRESS_EN", "Fictional Address")
    monkeypatch.setattr(settings, "SELLER_ADDRESS_RU", "Условный адрес")
    monkeypatch.setattr(settings, "SELLER_CONTACT_PHONE", "+1 202-555-0147")
    monkeypatch.setattr(settings, "REFUND_POLICY_PUBLICATION_DATE", date(2026, 1, 1))


def expected_urls(path):
    return {
        "en": (
            f"{PUBLIC_BASE_URL}/" if path == "/" else f"{PUBLIC_BASE_URL}{path}?lang=en"
        ),
        "ru": f"{PUBLIC_BASE_URL}{path}?lang=ru",
    }


def test_robots_allows_crawling_and_advertises_configured_sitemap(
    client, public_base_url
):
    response = client.get(
        "/robots.txt", headers=UNTRUSTED_HEADERS, params=PRIVATE_PARAMS
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    assert response.text.splitlines() == [
        "User-agent: *",
        "Allow: /",
        "",
        f"Sitemap: {PUBLIC_BASE_URL}/sitemap.xml",
    ]


@pytest.mark.parametrize("path", ["/robots.txt", "/sitemap.xml"])
def test_discovery_endpoints_support_head(client, public_base_url, path):
    response = client.head(path)
    assert response.status_code == 200
    assert response.content == b""
    assert int(response.headers["content-length"]) > 0


@pytest.mark.parametrize("legal_paths", [(), (SELLER,), (SELLER, POLICY)])
def test_sitemap_only_lists_available_canonical_urls(
    client, public_base_url, published_legal_pages, monkeypatch, legal_paths
):
    if SELLER not in legal_paths:
        monkeypatch.setattr(settings, "SELLER_ADDRESS_RU", "")
    elif POLICY not in legal_paths:
        monkeypatch.setattr(settings, "REFUND_POLICY_PUBLICATION_DATE", None)
    for path in (SELLER, POLICY):
        assert client.get(path).status_code == (200 if path in legal_paths else 404)

    client.cookies.set("sb_lang", "ru")
    response = client.get(
        "/sitemap.xml",
        headers=UNTRUSTED_HEADERS,
        params={**PRIVATE_PARAMS, "lang": "ru"},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/xml"
    root = ElementTree.fromstring(response.content)
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    assert root.tag == f"{ns}urlset"
    urls = [loc.text for loc in root.findall(f"{ns}url/{ns}loc")]
    expected = [
        url
        for path in PUBLIC_PATHS + legal_paths
        for url in expected_urls(path).values()
    ]
    assert len(root) == len(expected)
    assert sorted(urls) == sorted(expected)


def test_sitemap_omits_unlisted_product(client, public_base_url, monkeypatch):
    monkeypatch.setattr("app.products_catalog.PRODUCTS", [])
    assert client.get("/products/smartbudget").status_code == 404
    response = client.get("/sitemap.xml")
    assert response.status_code == 200
    assert "/products/smartbudget" not in response.text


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
        (
            "/consultations",
            "en",
            "Consultations · SmartBudget",
            "Get individual guidance",
        ),
        ("/consultations", "ru", "Консультации · SmartBudget", "Помогу разобраться"),
        (
            "/products/smartbudget",
            "en",
            "SmartBudget · See how today's decisions could affect your financial future.",
            "SmartBudget helps you forecast",
        ),
        (
            "/products/smartbudget",
            "ru",
            "SmartBudget · Узнайте, как сегодняшние решения повлияют на ваши финансы завтра.",
            "SmartBudget помогает прогнозировать",
        ),
        (
            SELLER,
            "en",
            "Seller Information · SmartBudget",
            "Find official seller details",
        ),
        (SELLER, "ru", "Сведения о продавце · SmartBudget", "Официальные сведения"),
        (
            POLICY,
            "en",
            "SmartBudget — Cancellation and Refund Policy",
            "Read the SmartBudget",
        ),
        (POLICY, "ru", "SmartBudget — Политика отмены и возвратов", "Условия отмены"),
    ],
)
def test_localized_page_and_social_metadata_use_configured_urls(
    client, public_base_url, published_legal_pages, path, lang, title, description_start
):
    response = client.get(
        path,
        params={"lang": lang, **PRIVATE_PARAMS},
        headers=UNTRUSTED_HEADERS,
    )
    assert response.status_code == 200
    assert "x-robots-tag" not in response.headers
    assert f'<html lang="{lang}">' in response.text
    metadata = HeadMetadata(response.text)
    social = metadata.social
    urls = expected_urls(path)
    page_url = urls[lang]
    assert metadata.canonicals == [page_url]
    assert metadata.alternates == [
        {"rel": "alternate", "hreflang": locale, "href": url}
        for locale, url in urls.items()
    ]

    html_title = title
    if path == "/about":
        html_title = (
            "Андрей Хохлов — SmartBudget"
            if lang == "ru"
            else "Andrey Khokhlov — SmartBudget"
        )
    elif path == "/faq":
        html_title += " · SmartBudget"
    assert f"<title>{html_title}</title>" in unescape(response.text)

    description = social["og:description"]
    assert description.startswith(description_start)
    assert metadata.descriptions == [description]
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
        **({"twitter:url": page_url} if path in ("/", "/about") else {}),
    }


def test_catalogue_canonical_tracks_cookie_resolved_language(client, public_base_url):
    client.cookies.set("sb_lang", "ru")
    response = client.get("/")

    assert response.status_code == 200
    metadata = HeadMetadata(response.text)
    assert metadata.canonicals == [f"{PUBLIC_BASE_URL}/?lang=ru"]
    assert metadata.social["og:url"] == f"{PUBLIC_BASE_URL}/?lang=ru"
    assert [(link["hreflang"], link["href"]) for link in metadata.alternates] == [
        ("en", f"{PUBLIC_BASE_URL}/"),
        ("ru", f"{PUBLIC_BASE_URL}/?lang=ru"),
    ]


def test_no_host_fallback_without_a_configured_public_base(client, monkeypatch):
    monkeypatch.setattr(settings, "PUBLIC_BASE_URL", None)
    response = client.get("/about", headers={"Host": "request.example.test"})

    assert response.status_code == 200
    metadata = HeadMetadata(response.text)
    assert metadata.social == {}
    assert metadata.canonicals == []
    assert metadata.alternates == []
    assert metadata.descriptions[0].startswith("I develop SmartBudget")
    assert (
        client.get("/robots.txt", headers=UNTRUSTED_HEADERS).text
        == "User-agent: *\nAllow: /\n"
    )
    assert client.get("/sitemap.xml", headers=UNTRUSTED_HEADERS).status_code == 503


@pytest.mark.parametrize(
    ("path", "status", "cache_control", "referrer_policy"),
    [
        ("/admin/login", 200, None, None),
        ("/admin/products", 403, None, None),
        ("/products/1/releases", 403, None, None),
        ("/products/1/releases/new", 403, None, None),
        ("/consultations/checkout/123?currency=EUR", 404, None, None),
        ("/refund-request", 200, "no-store", None),
        ("/v1/health", 200, None, None),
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
            "/feedback?message_type=download_issue&support_reference=DL-ABCDEFGH",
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
    assert_noindex(response)
    assert HeadMetadata(response.text).social == {}
    if cache_control:
        assert response.headers["cache-control"] == cache_control
    if referrer_policy:
        assert response.headers["referrer-policy"] == referrer_policy


def assert_noindex(response):
    assert response.headers["x-robots-tag"] == "noindex"
    metadata = HeadMetadata(response.text)
    assert metadata.canonicals == metadata.alternates == metadata.descriptions == []


def test_authenticated_admin_and_public_feedback_are_not_indexed(
    auth_client, public_base_url
):
    admin = auth_client.get("/admin/products")
    feedback = auth_client.get("/feedback")
    assert admin.status_code == feedback.status_code == 200
    assert_noindex(admin)
    assert_noindex(feedback)
    assert HeadMetadata(admin.text).social == {}
    assert HeadMetadata(feedback.text).social["og:title"]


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
    reviews = client.get(f"/reviews/{product.slug}?lang=en")

    assert selection.status_code == checkout.status_code == reviews.status_code == 200
    for response in (selection, checkout, reviews):
        assert_noindex(response)
    assert HeadMetadata(reviews.text).social["og:title"]
    assert (
        HeadMetadata(selection.text).social["og:title"] == "Выберите версию SmartBudget"
    )
    assert HeadMetadata(checkout.text).social == {}
