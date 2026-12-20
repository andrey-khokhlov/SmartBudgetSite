from fastapi import Request

from app.core.config import settings
from app.web.discoverability import indexable_paths, localized_urls


def public_navigation_context(request: Request) -> dict[str, object]:
    """Provide shared header state without echoing capability paths or hosts."""
    path = request.scope["path"]
    section: str | None
    if path == "/about":
        section = "about"
    elif path == "/" or path.startswith(("/products/", "/checkout/")):
        section = "products"
    elif path == "/consultations" or path.startswith("/consultations/checkout/"):
        section = "consultations"
    elif path == "/legal/seller-information":
        section = "seller_information"
    elif path == "/legal/refund-policy":
        section = "refund_policy"
    else:
        section = None

    def language_switch_url(lang: str, query: str | None = None) -> str:
        url = request.url if query is None else request.url.replace(query=query)
        # Query-relative links retain the current path, including protected paths.
        return f"?{url.include_query_params(lang=lang).query}"

    indexable = path in indexable_paths()
    return {
        "indexable": indexable,
        "canonical_urls": localized_urls(path) if indexable else {},
        "public_navigation_section": section,
        "language_switch_url": language_switch_url,
        "seller_information_available": settings.seller_information_available,
        "refund_policy_available": settings.refund_policy_available,
    }
