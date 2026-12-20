from xml.etree import ElementTree

from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import PlainTextResponse
from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.config import settings
from app.products_catalog import product_by_slug

router = APIRouter(include_in_schema=False)


def indexable_paths() -> list[str]:
    """Only published, bilingual content belongs in search results."""
    paths = ["/", "/about", "/consultations", "/faq"]
    if product_by_slug("smartbudget"):
        paths.append("/products/smartbudget")
    if settings.seller_information_available:
        paths.append("/legal/seller-information")
    if settings.refund_policy_available:
        paths.append("/legal/refund-policy")
    return paths


def localized_urls(path: str) -> dict[str, str]:
    base = settings.PUBLIC_BASE_URL
    if not base:
        return {}
    return {
        "en": f"{base}{path}" if path == "/" else f"{base}{path}?lang=en",
        "ru": f"{base}{path}?lang=ru",
    }


@router.api_route("/robots.txt", methods=["GET", "HEAD"])
def robots() -> PlainTextResponse:
    rules = "User-agent: *\nAllow: /\n"
    if settings.PUBLIC_BASE_URL:
        rules += f"\nSitemap: {settings.PUBLIC_BASE_URL}/sitemap.xml\n"
    return PlainTextResponse(rules)


@router.api_route("/sitemap.xml", methods=["GET", "HEAD"])
def sitemap() -> Response:
    if not settings.PUBLIC_BASE_URL:
        raise HTTPException(status_code=503, detail="Sitemap unavailable")

    root = ElementTree.Element(
        "urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
    )
    for path in indexable_paths():
        for url in localized_urls(path).values():
            entry = ElementTree.SubElement(root, "url")
            ElementTree.SubElement(entry, "loc").text = url
    return Response(
        ElementTree.tostring(root, encoding="utf-8", xml_declaration=True),
        media_type="application/xml",
    )


class NoIndexMiddleware:
    """Cover non-HTML responses, including access denials and download redirects."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope["path"]
        if (
            path.startswith("/static/")
            or path in ("/favicon.ico", "/robots.txt", "/sitemap.xml", "/products")
            or path in indexable_paths()
        ):
            await self.app(scope, receive, send)
            return

        async def send_noindex(message: Message) -> None:
            if message["type"] == "http.response.start":
                MutableHeaders(scope=message)["X-Robots-Tag"] = "noindex"
            await send(message)

        await self.app(scope, receive, send_noindex)
