import logging
from urllib.parse import urlencode

from fastapi import (
    APIRouter,
    Request,
    HTTPException,
    Depends,
    Form,
    Query,
    File,
    UploadFile,
)
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from app.services.calendly.calendly_api_client import CalendlyAPIError
from app.services.calendly.share_service import provision_booking_share
from fastapi.templating import Jinja2Templates

from app.products_catalog import products_index, product_by_slug
from app.faq_content import FAQ_GROUPS
from app.core.i18n import get_lang, refund_request_acknowledgement, set_lang_cookie, t
from app.web.admin_refund_requests import gmail_refund_drafts
from app.web.navigation import public_navigation_context
from app.core.config import PAYMENT_RESULT_PATH, settings
from app.core.checkout_attempts import CheckoutAttemptClaim
from app.core.sale_reference import SALE_REFERENCE_PATTERN
from app.dependencies import get_db, require_admin
from app.repositories.feedback_admin_repository import FeedbackAdminRepository
from app.repositories.refund_request_repository import (
    find_refund_request_by_token,
    list_refund_requests,
    list_sale_refund_request_statuses,
)
from app.repositories.products_repository import ProductsRepository
from app.repositories.service_addon_repository import ServiceAddonRepository
from app.repositories.sales_repository import (
    get_sale_by_reference,
    list_admin_sales,
    list_sales_for_purchase_email,
)
from app.services.admin_sales_service import describe_admin_payment
from app.schemas.feedback import PURCHASE_SUPPORT_TYPES, FeedbackMessageType
from app.services.admin_consultation_service import get_consultation_entitlements
from app.services.consultation_capacity_service import (
    ConsultationCapacityUnavailableError,
    consultation_sales_available,
    get_consultation_capacity,
    require_consultation_sales_available,
    set_consultation_sales_suspended,
)
from app.services.consultation_offer_admin_service import (
    ConsultationOfferInputError,
    ConsultationOfferNotFoundError,
    ConsultationOfferPersistenceError,
    create_consultation_offer,
    get_consultation_offer,
    get_consultation_offer_form_options,
    list_consultation_offers,
    update_consultation_offer,
)
from app.services.feedback_service import (
    has_public_reviews,
    list_public_reviews,
    send_feedback_reply,
    toggle_feedback_publish,
    toggle_feedback_resolved,
    save_feedback_reply_draft,
)
from app.services.feedback_attachment_service import (
    get_feedback_attachment_download,
)
from app.services.feedback_prefill_service import (
    get_download_feedback_prefill_context,
)
from app.services.feedback_workspace_service import (
    describe_feedback_purchase,
    resolve_feedback_reference,
)
from app.services.consultation_entitlement_service import (
    expire_due_consultation_entitlements,
    get_valid_consultation_entitlement_by_token,
)
from app.services.download_entitlement_service import (
    get_download_support_reference_by_token,
    get_valid_download_entitlement_by_token,
    record_download_attempt,
)
from app.services.product_release_service import (
    ProductReleaseService,
    ReleaseArchiveTooLargeError,
    ReleaseConflictError,
    ReleaseNotFoundError,
    ReleasePersistenceError,
    ReleaseProductNotFoundError,
    ReleasePublicationConflictError,
    ReleaseReconciliationRequiredError,
    ReleaseStorageUnavailableError,
    ReleaseUploadValidationError,
)
from app.services.payment_service import (
    CheckoutValidationError,
    PaymentCheckoutError,
    PaymentReconciliationRequiredError,
    ProductReleaseUnavailableError,
    initiate_lava_top_product_checkout,
    initiate_lava_top_standalone_consultation_checkout,
    normalize_checkout_email,
    resolve_lava_top_payment_result,
    resolve_standalone_consultation_checkout,
)
from app.services.payment_provider_offer_service import (
    PaymentProviderOfferInputError,
    PaymentProviderOfferPersistenceError,
    PaymentProviderOfferProductNotFoundError,
    get_lava_top_product_configuration,
    set_lava_top_product_offer,
)
from app.services.purchase_email_delivery_service import (
    authorize_reconciliation_resend,
    deliver_purchase_email_after_payment_commit,
)
from app.services.purchase_access_recovery_service import (
    MAX_REASON_LENGTH,
    VERIFICATION_METHODS,
    VERIFY_CONFIRMATION,
    RecoveryConflictError,
    RecoveryInputError,
    prepare_purchase_access_recovery,
    recovery_admin_state,
    send_purchase_access_recovery,
)
from app.services.refund_eligibility_service import assess_voluntary_refund_window
from app.services.refund_request_service import (
    MAX_MESSAGE_LENGTH,
    SUBMISSION_TOKEN_PATTERN,
    RefundRequestAction,
    RefundRequestConflictError,
    RefundRequestNotFoundError,
    RefundRequestPersistenceError,
    RefundRequestValidationError,
    record_refund_request_action,
    submit_refund_request,
)
from secrets import token_hex
from app.services.refund_service import (
    ALTERNATIVE_DISPOSITION_EXCEPTION_REASONS,
    AlternativeRefundVerification,
    RefundConflictError,
    RefundEligibilityError,
    RefundNotFoundError,
    RefundPersistenceError,
    RefundVerificationRequiredError,
    confirm_full_refund,
    get_refund_sale_for_admin,
    start_full_refund,
    unresolved_consultation_dispositions,
)
from app.services.consultation_cancellation_service import (
    check_consultation_cancellation_result,
    disposition_unavailable,
    has_meeting_for_disposition,
)
from app.services.storage.r2_storage_service import R2SignedUrlError, R2StorageService
from app.models.enums import PaymentStatus, SaleItemType
from app.models.product import ALLOWED_EDITIONS, ALLOWED_PRODUCT_STATUSES, Product
from app.models.product_price import ProductPrice
from app.utils.product_utils import get_product_package
from app.web.feedback_workspace import (
    RECOVERY_RESULTS,
    ConfirmedPurchase,
    FeedbackFilters,
    feedback_filters,
    new_feedback_form,
    purchase_identity,
    require_feedback_form,
    set_confirmed_purchase,
)

from app.core.refund_request_csrf import (
    create_csrf_cookie_value,
    verify_csrf_token,
)

from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from datetime import UTC, datetime, timezone, timedelta
from decimal import Decimal

moscow_tz = timezone(timedelta(hours=3))
logger = logging.getLogger(__name__)

router = APIRouter()

templates = Jinja2Templates(
    directory="app/templates", context_processors=[public_navigation_context]
)

ADMIN_COOKIE_NAME = "admin_token"

admin_router = APIRouter(dependencies=[Depends(require_admin)])
CAPACITY_ADMIN_ACTION = "/admin/consultation-offers/capacity"
CAPACITY_CSRF_CONTEXT = "consultation-capacity-csrf:v1"
REFUND_REQUEST_ADMIN_CSRF_CONTEXT = "refund-request-admin-lifecycle-csrf:v1"
CONSULTATION_DISPOSITION_PATH = (
    "/admin/sales/{sale_id}/consultations/{entitlement_id}/disposition"
)
CONSULTATION_DISPOSITION_CSRF_CONTEXT = (
    "consultation-disposition-csrf:v1:{sale_id}:{entitlement_id}"
)


def render(
    request: Request,
    template_name: str,
    context: dict,
    *,
    status_code: int = 200,
    document_lang: str | None = None,
    language: str | None = None,
):
    request_lang = get_lang(request)
    lang = language if language is not None else request_lang
    resolved_document_lang = document_lang if document_lang is not None else lang

    response = templates.TemplateResponse(
        request,
        template_name,
        {
            "lang": lang,
            "t": lambda k: t(lang, k),
            **context,
            "document_lang": resolved_document_lang,
            "public_base_url": settings.PUBLIC_BASE_URL,
        },
        status_code=status_code,
    )

    if (request.query_params.get("lang") or "").lower() in {"en", "ru"}:
        set_lang_cookie(response, request_lang)

    return response


DOWNLOAD_ERROR_TRANSLATION_KEYS = {
    "Download link was not found.": "download_error_unknown",
    "Download link has expired.": "download_error_expired",
    "Download link has been cancelled.": "download_error_cancelled",
    "This download has already been completed.": "download_error_completed",
    "Download attempt limit has been reached.": "download_error_attempt_limit",
    "Download release was not found.": "download_error_missing_release",
}

CONSULTATION_ERROR_TRANSLATION_KEYS = {
    "Consultation booking link was not found.": "consultation_booking_error_unknown",
    "Consultation booking link is no longer available.": "consultation_booking_error_cancelled",
    "Consultation booking link has expired.": "consultation_booking_error_expired",
    "This consultation has already been booked.": "consultation_booking_error_booked",
    "Invalid consultation booking form.": "consultation_booking_error_form",
}


def _feedback_prefill_url(
    request: Request,
    support_reference: str | None,
    *,
    message_type: FeedbackMessageType = FeedbackMessageType.DOWNLOAD_ISSUE,
) -> str:
    params = {
        "message_type": message_type.value,
        "lang": get_lang(request),
    }
    if support_reference is not None:
        params["support_reference"] = support_reference
    return str(request.url_for("feedback_page").include_query_params(**params))


def _render_download_error(
    request: Request,
    exc: HTTPException,
    support_reference: str | None,
):
    error_key = DOWNLOAD_ERROR_TRANSLATION_KEYS.get(
        str(exc.detail),
        "download_error_unavailable",
    )

    return render(
        request,
        "download.html",
        {
            "error_key": error_key,
            "feedback_url": _feedback_prefill_url(request, support_reference),
        },
        status_code=exc.status_code,
    )


def _render_consultation_error(request: Request, exc: HTTPException):
    error_key = CONSULTATION_ERROR_TRANSLATION_KEYS.get(str(exc.detail))
    if error_key is None and exc.status_code >= 500:
        error_key = "consultation_booking_error_temporary"
    if error_key is None:
        raise exc

    return render(
        request,
        "consultation_booking.html",
        {
            "error_key": error_key,
            "feedback_url": _feedback_prefill_url(
                request, None, message_type=FeedbackMessageType.PURCHASE_SUPPORT
            ),
        },
        status_code=exc.status_code,
    )


def _as_moscow_time(value: datetime) -> datetime:
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.astimezone(moscow_tz)


def _format_file_size(file_size: int | None) -> str | None:
    if file_size is None:
        return None
    if file_size < 1024:
        return f"{file_size} B"
    if file_size < 1024 * 1024:
        return f"{file_size / 1024:.1f} KB"
    return f"{file_size / (1024 * 1024):.1f} MB"


def _format_release_upload_limit(max_bytes: int) -> str:
    bytes_per_mib = 1024 * 1024
    if max_bytes % bytes_per_mib == 0:
        return f"{max_bytes // bytes_per_mib} MiB"
    return f"{max_bytes} bytes"


def _render_product_release_upload_error(
    *,
    request: Request,
    db: Session,
    product_id: int,
    error_code: str,
    status_code: int,
    operation_id: str | None = None,
    validation_message: str | None = None,
    submitted_version: str | None = None,
    submitted_release_notes: str | None = None,
):
    try:
        product = db.get(Product, product_id)
        releases = (
            ProductReleaseService(db).list_releases_by_product_id(product_id)
            if product is not None
            else []
        )
    except Exception:
        db.rollback()
        product = None
        releases = []

    return render(
        request,
        "admin_product_release_form.html",
        {
            "product": product,
            "product_id": product_id,
            "package": (
                get_product_package(str(product.slug)) if product is not None else None
            ),
            "latest_release": releases[0] if releases else None,
            "upload_error": error_code,
            "operation_id": operation_id,
            "validation_message": validation_message,
            "submitted_version": submitted_version,
            "submitted_release_notes": submitted_release_notes,
        },
        status_code=status_code,
        document_lang="en",
    )


def _render_product_release_publication_error(
    *,
    request: Request,
    db: Session,
    product_id: int,
    error_code: str,
    status_code: int,
):
    db.rollback()
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    releases = ProductReleaseService(db).list_releases_by_product_id(product_id)
    return render(
        request,
        "admin_product_releases.html",
        {
            "product": product,
            "product_id": product_id,
            "releases": releases,
            "package": get_product_package(str(product.slug)),
            "publication_error": error_code,
        },
        status_code=status_code,
        document_lang="en",
    )


def format_money(value, lang: str = "ru"):
    """
    Format numeric value according to UI language.

    Business rules:
    - RU uses spaces for thousands and comma as decimal separator.
    - EN uses comma for thousands and dot as decimal separator.

    Side effects:
    - None. Formatting only.

    Invariants/restrictions:
    - Always returns value with 2 decimal places.
    """

    amount = Decimal(value)

    formatted = f"{amount:,.2f}"

    if lang == "ru":
        return formatted.replace(",", " ").replace(".", ",")

    return formatted


templates.env.filters["money"] = format_money
templates.env.filters["as_moscow_time"] = _as_moscow_time


@router.api_route("/favicon.ico", methods=["GET", "HEAD"], include_in_schema=False)
async def favicon():
    return FileResponse(
        "app/static/img/brand/favicon.ico",
        media_type="image/vnd.microsoft.icon",
    )


@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return render(request, "products.html", {"products": products_index()})


@router.get("/about", response_class=HTMLResponse)
async def about(request: Request):
    return render(request, "index.html", {})


@router.get("/products", response_class=RedirectResponse, status_code=308)
async def products(request: Request):
    query = request.url.query
    location = f"/?{query}" if query else "/"
    return RedirectResponse(location, status_code=308)


@router.get("/faq", response_class=HTMLResponse)
async def faq(request: Request):
    open_question = (
        "system-requirements-question"
        if request.query_params.get("open") == "system-requirements"
        else None
    )
    return render(
        request,
        "faq.html",
        {"faq_groups": FAQ_GROUPS, "faq_open_question": open_question},
    )


@router.get("/legal/seller-information", response_class=HTMLResponse)
async def seller_information_page(request: Request):
    if not settings.seller_information_available:
        raise HTTPException(status_code=404)

    address = (
        settings.SELLER_ADDRESS_RU
        if get_lang(request) == "ru"
        else settings.SELLER_ADDRESS_EN
    )
    return render(
        request,
        "seller_information.html",
        {
            "seller_address": address.strip(),
            "seller_phone": settings.SELLER_CONTACT_PHONE.strip(),
        },
    )


@router.get("/legal/refund-policy", response_class=HTMLResponse)
async def refund_policy_page(request: Request):
    if not settings.refund_policy_available:
        raise HTTPException(status_code=404)

    return render(
        request,
        "refund_policy.html",
        {"publication_date": settings.REFUND_POLICY_PUBLICATION_DATE},
    )


@router.get("/feedback", response_class=HTMLResponse)
async def feedback_page(
    request: Request,
    message_type: str | None = Query(default=None),
    support_reference: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    preselectable_types = (
        *PURCHASE_SUPPORT_TYPES,
        FeedbackMessageType.PRODUCT_FEEDBACK.value,
    )
    preselected_type = message_type if message_type in preselectable_types else None
    prefill_context = (
        get_download_feedback_prefill_context(
            db,
            support_reference,
            get_lang(request),
        )
        if preselected_type == FeedbackMessageType.DOWNLOAD_ISSUE
        and support_reference is not None
        else None
    )
    response = render(
        request,
        "feedback.html",
        {
            "preselected_type": preselected_type,
            "purchase_support_types": PURCHASE_SUPPORT_TYPES,
            "prefill_context": prefill_context,
            "unprefilled_feedback_url": _feedback_prefill_url(request, None),
            "language_switch_query": (
                request.url.include_query_params(
                    support_reference=prefill_context.support_reference
                ).query
                if prefill_context is not None
                else request.url.remove_query_params("support_reference").query
            ),
        },
    )
    if prefill_context is not None:
        response.headers["Cache-Control"] = "private, no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
    return response


@router.get("/download/{download_token}", response_class=HTMLResponse)
def download_page(
    download_token: str,
    request: Request,
    db: Session = Depends(get_db),
):
    try:
        entitlement = get_valid_download_entitlement_by_token(db, download_token)
    except HTTPException as exc:
        support_reference = get_download_support_reference_by_token(
            db,
            download_token,
        )
        return _render_download_error(
            request,
            exc,
            support_reference,
        )

    release = entitlement.release
    product_name = (
        release.product.name
        if release.product is not None
        else entitlement.sale_item.item_name
    )

    # return render(
    #     request,
    #     "download.html",
    #     {
    #         "product_name": "SmartBudget Standard",
    #         "release": type(
    #             "Release",
    #             (),
    #             {
    #                 "version": "1.2.0",
    #                 "original_filename": "SmartBudget_v1.2.0.zip",
    #                 "sha256_hash": "3b2d6f7d8a4d0b2e1f8b6c5a4d3e2f1c9b8a7d6e5f4c3b2a1d0e9f8a7b6c5d4",
    #             },
    #         )(),
    #         "released_at": datetime.now(UTC),
    #         "expires_at": datetime.now(UTC),
    #         "file_size": "18.6 MB",
    #         "support_reference": "DL-8F3A19",
    #         "signed_url_ttl_minutes": 15,
    #     },
    # )

    return render(
        request,
        "download.html",
        {
            "entitlement": entitlement,
            "release": release,
            "product_name": product_name,
            "file_size": _format_file_size(release.file_size),
            "released_at": (
                _as_moscow_time(release.released_at)
                if release.released_at is not None
                else None
            ),
            "expires_at": (
                entitlement.expires_at.astimezone(UTC)
                if entitlement.expires_at.tzinfo is not None
                else entitlement.expires_at.replace(tzinfo=UTC)
            ),
            "feedback_url": _feedback_prefill_url(
                request,
                entitlement.support_reference,
            ),
            "signed_url_ttl_minutes": (settings.DOWNLOAD_SIGNED_URL_TTL_SECONDS + 59)
            // 60,
        },
    )


@router.post("/download/{download_token}")
def issue_download(
    download_token: str,
    request: Request,
    db: Session = Depends(get_db),
):
    try:
        entitlement = record_download_attempt(db, download_token)
    except HTTPException as exc:
        support_reference = get_download_support_reference_by_token(
            db,
            download_token,
        )
        return _render_download_error(
            request,
            exc,
            support_reference,
        )

    try:
        # Local signing stays under the entitlement lock acquired by the POST.
        signed_url = R2StorageService().generate_signed_get_url(
            storage_key=entitlement.release.storage_key,
            download_filename=entitlement.release.original_filename,
        )
    except (HTTPException, R2SignedUrlError):
        return _render_download_error(
            request,
            HTTPException(
                status_code=503,
                detail="Download storage is temporarily unavailable.",
            ),
            entitlement.support_reference,
        )
    finally:
        # A storage failure still consumes the recorded attempt.
        db.commit()

    return RedirectResponse(url=signed_url, status_code=303)


@router.get("/products/{slug}", response_class=HTMLResponse)
async def product_detail(
    request: Request, slug: str, db: Session = Depends(get_db)
):
    product = product_by_slug(slug)
    if not product:
        raise HTTPException(status_code=404)

    template_name = (
        "sm_landing.html" if slug == "smartbudget" else "product_detail.html"
    )
    show_reviews_link = False
    product_price = None
    if slug == "smartbudget":
        sku = _smartbudget_locale_sku(get_lang(request))
        try:
            show_reviews_link = has_public_reviews(db, product_slug=sku)
        except SQLAlchemyError as exc:
            logger.warning(
                "Landing review visibility check failed for %s (%s)",
                sku,
                type(exc).__name__,
            )
            try:
                db.rollback()
            except SQLAlchemyError as rollback_error:
                logger.warning(
                    "Landing review visibility rollback failed for %s (%s)",
                    sku,
                    type(rollback_error).__name__,
                )
        try:
            repository = ProductsRepository(db)
            catalog_product, price = repository.get_product_with_active_price_by_slug(sku)
            if (
                catalog_product is not None
                and catalog_product.family_slug == slug
                and catalog_product.status == "in_sale"
                and price is not None
                and price.amount.is_finite()
                and price.amount > 0
            ):
                product_price = price
        except SQLAlchemyError as exc:
            logger.warning(
                "Landing price lookup failed for %s (%s)", sku, type(exc).__name__
            )
            try:
                db.rollback()
            except SQLAlchemyError as rollback_error:
                logger.warning(
                    "Landing price lookup rollback failed for %s (%s)",
                    sku,
                    type(rollback_error).__name__,
                )

    return render(
        request,
        template_name,
        {
            "product": product,
            "show_reviews_link": show_reviews_link,
            "product_price": product_price,
            "bundle_checkout_enabled": settings.BUNDLE_CHECKOUT_ENABLED,
        },
    )


@admin_router.get("/admin/feedback", response_class=HTMLResponse)
async def admin_feedback_list(
    request: Request,
    filters: FeedbackFilters = Depends(feedback_filters),
    db: Session = Depends(get_db),
):
    page_size = 50
    repo = FeedbackAdminRepository(db)
    items_page = repo.list_feedback(
        limit=page_size + 1,
        offset=(filters.page - 1) * page_size,
        is_resolved={"open": False, "resolved": True, "all": None}[filters.status],
        category=filters.category,
        search=filters.search,
    )

    response = render(
        request,
        "admin_feedback_list.html",
        {
            "items": items_page[:page_size],
            "filters": filters,
            "counts": repo.counts_by_resolution(),
            "categories": list(FeedbackMessageType),
            "has_next": len(items_page) > page_size,
        },
        document_lang="en",
    )
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@admin_router.get("/admin/feedback/{feedback_id}", response_class=HTMLResponse)
def admin_feedback_detail(
    request: Request,
    feedback_id: int,
    filters: FeedbackFilters = Depends(feedback_filters),
    purchase_email: str | None = Query(default=None, max_length=200),
    candidate_page: int = Query(default=1, ge=1, le=40_000_000),
    db: Session = Depends(get_db),
):
    item = FeedbackAdminRepository(db).get_feedback_by_id(feedback_id)
    if item is None:
        raise HTTPException(status_code=404)

    path = f"/admin/feedback/{feedback_id}"
    is_purchase_support = item.type in PURCHASE_SUPPORT_TYPES
    purchase = form = form_context = identity = sale = None
    reference_guidance = selection_warning = candidate_error = ""
    candidates = []
    more_candidates = False
    normalized_email = (
        purchase_email if purchase_email is not None else (item.email or "")
    )
    if is_purchase_support:
        match = resolve_feedback_reference(db, item)
        sale = match.sale
        reference_guidance = match.guidance
        selection = ConfirmedPurchase.from_request(request, feedback_id)
        if sale is None and purchase_email is None and selection is not None:
            selected = get_sale_by_reference(db, selection.reference)
            if selected is not None and selection.matches(feedback_id, selected):
                sale = selected
                reference_guidance = (
                    "Purchase confirmed by the operator after an email lookup."
                )
            else:
                selection_warning = (
                    "The confirmed purchase changed. Search and confirm it again."
                )
        if sale is not None:
            purchase = describe_feedback_purchase(db, item, sale)
            identity = purchase_identity(sale)
            if not purchase.recovery_ineligible:
                form = new_feedback_form()
                form_context = (
                    f"feedback-recovery:v1:{feedback_id}:{sale.id}:{identity}"
                )
        elif normalized_email:
            try:
                normalized_email = normalize_checkout_email(normalized_email)
            except CheckoutValidationError:
                candidate_error = "Enter a valid purchase email."
            else:
                candidate_limit = 25
                candidates = list_sales_for_purchase_email(
                    db,
                    normalized_email,
                    limit=candidate_limit + 1,
                    offset=(candidate_page - 1) * candidate_limit,
                )
                more_candidates = len(candidates) > candidate_limit
                candidates = candidates[:candidate_limit]
                if candidates:
                    form = new_feedback_form()
                    form_context = (
                        f"feedback-select:v1:{feedback_id}:{normalized_email}"
                    )

    response = render(
        request,
        "admin_feedback_detail.html",
        {
            "item": item,
            "filters": filters,
            "path": path,
            "is_purchase_support": is_purchase_support,
            "purchase": purchase,
            "reference_guidance": reference_guidance,
            "selection_warning": selection_warning,
            "purchase_email": normalized_email,
            "candidate_error": candidate_error,
            "candidates": candidates,
            "candidate_page": candidate_page,
            "more_candidates": more_candidates,
            "form": form,
            "purchase_identity": identity,
            "recovery_results": RECOVERY_RESULTS,
            "recovery_verification_methods": VERIFICATION_METHODS,
            "recovery_verification_confirmation": VERIFY_CONFIRMATION,
            "recovery_reason_max_length": MAX_REASON_LENGTH,
            "recovery_delivery_enabled": settings.PURCHASE_EMAIL_DELIVERY_ENABLED,
        },
        document_lang="en",
    )
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    if form is not None and form_context is not None:
        form.set_cookie(response, request, path, context=form_context)
    return response


@admin_router.post("/admin/feedback/{feedback_id}/purchase/confirm")
def admin_feedback_confirm_purchase(
    request: Request,
    feedback_id: int,
    purchase_email: str = Form(..., max_length=200),
    purchase_reference: str = Form(..., max_length=64),
    csrf_id: str = Form(default=""),
    csrf_token: str = Form(default=""),
    filters: FeedbackFilters = Depends(feedback_filters),
    db: Session = Depends(get_db),
):
    require_feedback_form(
        request,
        csrf_id,
        csrf_token,
        context=f"feedback-select:v1:{feedback_id}:{purchase_email}",
    )
    item = FeedbackAdminRepository(db).get_feedback_by_id(feedback_id)
    if item is None:
        raise HTTPException(404, "Feedback not found.")
    if (
        item.type not in PURCHASE_SUPPORT_TYPES
        or resolve_feedback_reference(db, item).sale
    ):
        raise HTTPException(
            409, "Email-based selection is unavailable for this request."
        )
    sale = (
        get_sale_by_reference(db, purchase_reference)
        if SALE_REFERENCE_PATTERN.fullmatch(purchase_reference)
        else None
    )
    if sale is None or sale.customer_email.lower() != purchase_email:
        raise HTTPException(
            409, "The purchase no longer matches this search. Search again."
        )
    response = RedirectResponse(
        filters.url(f"/admin/feedback/{feedback_id}"), status_code=303
    )
    set_confirmed_purchase(response, request, feedback_id, sale)
    return response


def _check_feedback_recovery_case(request: Request, feedback_id: int, identity: str):
    selection = ConfirmedPurchase.from_request(request, feedback_id)

    def check_sale(db, sale):
        item = FeedbackAdminRepository(db).get_feedback_by_id(feedback_id)
        if item is None or item.type not in PURCHASE_SUPPORT_TYPES:
            raise RecoveryConflictError(
                "Purchase recovery is unavailable for this Feedback."
            )
        if identity != purchase_identity(sale):
            raise RecoveryConflictError(
                "The purchase details changed. Reload the Feedback workspace."
            )
        exact = resolve_feedback_reference(db, item).sale
        if exact is not None:
            if exact.id == sale.id:
                return
        elif selection is not None and selection.matches(feedback_id, sale):
            return
        raise RecoveryConflictError(
            "The purchase selection is stale. Identify the purchase again."
        )

    return check_sale


@admin_router.post("/admin/feedback/{feedback_id}/purchase-access/{sale_id}/prepare")
def admin_feedback_prepare_recovery(
    request: Request,
    feedback_id: int,
    sale_id: int,
    identity: str = Form(..., min_length=64, max_length=64),
    csrf_id: str = Form(default=""),
    csrf_token: str = Form(default=""),
    expected_recovery_id: int = Form(default=0, ge=0),
    verification: str = Form(default=""),
    verification_method: str = Form(default=""),
    reason: str = Form(default=""),
    invalidate_previous: str = Form(default=""),
    filters: FeedbackFilters = Depends(feedback_filters),
    db: Session = Depends(get_db),
):
    require_feedback_form(
        request,
        csrf_id,
        csrf_token,
        context=f"feedback-recovery:v1:{feedback_id}:{sale_id}:{identity}",
    )
    if invalidate_previous != "yes":
        raise HTTPException(
            400, "Confirm that preparing access invalidates the previous token."
        )
    try:
        result = prepare_purchase_access_recovery(
            db,
            sale_id=sale_id,
            request_id=csrf_id,
            expected_recovery_id=expected_recovery_id,
            verification=verification,
            verification_method=verification_method,
            reason=reason,
            check_sale=_check_feedback_recovery_case(request, feedback_id, identity),
        )
    except RecoveryInputError as exc:
        raise HTTPException(400, str(exc)) from exc
    except RecoveryConflictError as exc:
        raise HTTPException(409, str(exc)) from exc
    return RedirectResponse(
        filters.url(f"/admin/feedback/{feedback_id}", recovery_result=result),
        status_code=303,
    )


@admin_router.post("/admin/feedback/{feedback_id}/purchase-access/{sale_id}/send")
def admin_feedback_send_recovery(
    request: Request,
    feedback_id: int,
    sale_id: int,
    identity: str = Form(..., min_length=64, max_length=64),
    recovery_id: int = Form(..., ge=1),
    expected_attempt_count: int = Form(..., ge=0),
    csrf_id: str = Form(default=""),
    csrf_token: str = Form(default=""),
    filters: FeedbackFilters = Depends(feedback_filters),
    db: Session = Depends(get_db),
):
    require_feedback_form(
        request,
        csrf_id,
        csrf_token,
        context=f"feedback-recovery:v1:{feedback_id}:{sale_id}:{identity}",
    )
    try:
        result = send_purchase_access_recovery(
            db,
            sale_id=sale_id,
            recovery_id=recovery_id,
            expected_attempt_count=expected_attempt_count,
            check_sale=_check_feedback_recovery_case(request, feedback_id, identity),
        )
    except RecoveryConflictError as exc:
        raise HTTPException(409, str(exc)) from exc
    return RedirectResponse(
        filters.url(f"/admin/feedback/{feedback_id}", recovery_result=result),
        status_code=303,
    )


@admin_router.get(
    "/admin/feedback/{feedback_id}/attachments/{attachment_id}",
)
def admin_feedback_attachment_download(
    feedback_id: int,
    attachment_id: int,
    db: Session = Depends(get_db),
):
    attachment = get_feedback_attachment_download(
        db,
        feedback_id=feedback_id,
        attachment_id=attachment_id,
    )
    return FileResponse(
        path=attachment.path,
        media_type=attachment.content_type,
        filename=attachment.filename,
        headers={"X-Content-Type-Options": "nosniff"},
    )


@admin_router.post("/admin/feedback/{feedback_id}/resolve")
async def admin_feedback_resolve(
    feedback_id: int,
    filters: FeedbackFilters = Depends(feedback_filters),
    db: Session = Depends(get_db),
):
    toggle_feedback_resolved(db=db, feedback_id=feedback_id)

    return RedirectResponse(
        url=filters.url(f"/admin/feedback/{feedback_id}"),
        status_code=303,
    )


@admin_router.post("/admin/feedback/{feedback_id}/reply")
async def admin_feedback_save_reply(
    feedback_id: int,
    request: Request,
    filters: FeedbackFilters = Depends(feedback_filters),
    db: Session = Depends(get_db),
):
    form = await request.form()
    admin_reply = str(form.get("admin_reply", ""))

    save_feedback_reply_draft(
        db=db,
        feedback_id=feedback_id,
        admin_reply=admin_reply,
    )

    return RedirectResponse(
        url=filters.url(f"/admin/feedback/{feedback_id}", saved=1),
        status_code=303,
    )


@admin_router.post("/admin/feedback/{feedback_id}/publish")
async def admin_feedback_toggle_publish(
    feedback_id: int,
    filters: FeedbackFilters = Depends(feedback_filters),
    db: Session = Depends(get_db),
):
    toggle_feedback_publish(db=db, feedback_id=feedback_id)

    return RedirectResponse(
        url=filters.url(f"/admin/feedback/{feedback_id}"),
        status_code=303,
    )


@admin_router.post("/admin/feedback/{feedback_id}/send-email")
def send_feedback_email(
    feedback_id: int,
    filters: FeedbackFilters = Depends(feedback_filters),
    db: Session = Depends(get_db),
):
    try:
        send_feedback_reply(db=db, feedback_id=feedback_id)

        return RedirectResponse(
            url=filters.url(f"/admin/feedback/{feedback_id}", email_sent=1),
            status_code=303,
        )

    except HTTPException as e:
        return RedirectResponse(
            url=filters.url(f"/admin/feedback/{feedback_id}", error=str(e.detail)),
            status_code=303,
        )


@router.get("/reviews/{slug}", response_class=HTMLResponse)
async def reviews_page(
    slug: str,
    request: Request,
    db: Session = Depends(get_db),
):
    product = db.execute(
        select(Product).where(Product.slug == slug)
    ).scalar_one_or_none()

    if not product:
        raise HTTPException(status_code=404)

    reviews = list_public_reviews(db, product_id=product.id)

    return render(
        request,
        "reviews.html",
        {
            "reviews": reviews,
            "product": product,
        },
    )


def _smartbudget_locale_sku(lang: str) -> str:
    return "smartbudget-ru-standard" if lang == "ru" else "smartbudget-int-standard"


@router.get("/reviews")
async def reviews_redirect(request: Request):
    lang = get_lang(request)
    slug = _smartbudget_locale_sku(lang)
    return RedirectResponse(url=f"/reviews/{slug}?lang={lang}", status_code=307)


@admin_router.get("/admin/products")
async def admin_products_list(
    request: Request,
    db: Session = Depends(get_db),
):
    from app.repositories.products_repository import ProductsRepository

    repo = ProductsRepository(db)
    product_list = repo.list_products()

    lang = get_lang(request)

    return templates.TemplateResponse(
        request,
        "admin_products_list.html",
        {
            "products": product_list,
            "t": lambda key: t(lang, key),
            "document_lang": "en",
        },
    )


@admin_router.get("/admin/products/new")
async def admin_products_new(request: Request):
    return render(
        request,
        "admin_product_form.html",
        {
            "product": None,
            "active_price": None,
            "allowed_editions": sorted(ALLOWED_EDITIONS),
            "allowed_statuses": sorted(ALLOWED_PRODUCT_STATUSES),
            "form_action": "/admin/products/new",
            "page_title": "Create product",
        },
        document_lang="en",
    )


@admin_router.post("/admin/products/new")
async def admin_products_create(
    request: Request,
    db: Session = Depends(get_db),
    family_slug: str = Form(...),
    name: str = Form(...),
    slug: str = Form(...),
    edition: str = Form(...),
    archive_path: str = Form(default=""),
    price: Decimal = Form(...),
    currency_code: str = Form(...),
    status: str = Form(...),
):
    """
    Creates product and its initial active price.

    Business rules:
    - Product is stored in Product table
    - Product must belong to a product family
    - Price is stored in ProductPrice table
    - New price is created as active
    - Currency code is normalized to uppercase

    Side effects:
    - Inserts one row into products
    - Inserts one row into product_prices

    Invariants / restrictions:
    - price must not be stored in Product model
    - family_slug is required for purchase flow grouping
    - currency_code is stored as uppercase ISO-like code
    """

    product = Product(
        family_slug=family_slug.strip(),
        name=name.strip(),
        slug=slug.strip(),
        edition=edition,
        archive_path=archive_path.strip(),
        status=status,
    )

    try:
        db.add(product)
        db.flush()

        product_price = ProductPrice(
            product_id=product.id,
            currency_code=currency_code.strip().upper(),
            amount=price,
            is_active=True,
        )

        db.add(product_price)
        db.commit()

    except IntegrityError:
        db.rollback()

        return RedirectResponse(
            url="/admin/products/new?error=duplicate_product",
            status_code=303,
        )

    return RedirectResponse(
        url=f"/products/{product.id}/releases",
        status_code=303,
    )


@admin_router.get("/admin/products/{product_id}/edit")
async def admin_products_edit(
    product_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    """
    Opens edit form for existing product with active price.

    Business rules:
    - Product must exist
    - Active price is loaded separately from ProductPrice
    - Form must receive both product and current active price

    Side effects:
    - None

    Invariants / restrictions:
    - Returns 404 if product not found
    """

    from sqlalchemy import select

    from app.models.product_price import ProductPrice

    product = db.get(Product, product_id)

    if not product:
        raise HTTPException(status_code=404)

    active_price = db.execute(
        select(ProductPrice).where(
            ProductPrice.product_id == product_id,
            ProductPrice.is_active == True,  # noqa: E712
        )
    ).scalar_one_or_none()
    lava_top_configuration = get_lava_top_product_configuration(
        db,
        product=product,
    )

    lang = get_lang(request)

    return templates.TemplateResponse(
        request,
        "admin_product_form.html",
        {
            "t": lambda key: t(lang, key),
            "document_lang": "en",
            "product": product,
            "active_price": active_price,
            "lava_top_configuration": lava_top_configuration,
            "allowed_editions": sorted(ALLOWED_EDITIONS),
            "allowed_statuses": sorted(ALLOWED_PRODUCT_STATUSES),
            "form_action": f"/admin/products/{product_id}/edit",
            "page_title": "Edit product",
        },
    )


@admin_router.post("/admin/products/{product_id}/edit")
async def admin_products_update(
    product_id: int,
    request: Request,
    db: Session = Depends(get_db),
    name: str = Form(...),
    slug: str = Form(...),
    edition: str = Form(...),
    price: Decimal = Form(...),
    currency_code: str = Form(...),
    status: str = Form(...),
):
    """
    Updates product fields and replaces active price if needed.

    Business rules:
    - Product must exist
    - Product fields are stored in Product
    - Price is stored in ProductPrice
    - Only one active price per product/currency should remain active

    Side effects:
    - Updates Product row
    - May deactivate existing active ProductPrice row
    - May insert new active ProductPrice row

    Invariants / restrictions:
    - Returns 404 if product not found
    - currency_code is normalized to uppercase
    """

    from sqlalchemy import select

    from app.models.product_price import ProductPrice

    product = db.get(Product, product_id)

    if not product:
        raise HTTPException(status_code=404)

    product.name = name.strip()
    product.slug = slug.strip()
    product.edition = edition
    product.status = status

    normalized_currency = currency_code.strip().upper()

    active_price = db.execute(
        select(ProductPrice).where(
            ProductPrice.product_id == product_id,
            ProductPrice.is_active == True,  # noqa: E712
        )
    ).scalar_one_or_none()

    should_replace_price = (
        active_price is None
        or active_price.amount != price
        or active_price.currency_code != normalized_currency
    )

    if should_replace_price:
        if active_price:
            active_price.is_active = False

        new_price = ProductPrice(
            product_id=product.id,
            currency_code=normalized_currency,
            amount=price,
            is_active=True,
        )
        db.add(new_price)

    db.commit()

    return RedirectResponse(
        url="/admin/products",
        status_code=303,
    )


@admin_router.post("/admin/products/{product_id}/payment-provider-offers/lava-top")
async def admin_product_lava_top_offer_update(
    product_id: int,
    db: Session = Depends(get_db),
    external_offer_id: str = Form(...),
):
    try:
        change = set_lava_top_product_offer(
            db,
            product_id=product_id,
            external_offer_id=external_offer_id,
        )
    except PaymentProviderOfferInputError:
        return RedirectResponse(
            url=(
                f"/admin/products/{product_id}/edit"
                "?provider_error=invalid_external_offer_id"
            ),
            status_code=303,
        )
    except PaymentProviderOfferProductNotFoundError:
        raise HTTPException(status_code=404) from None
    except PaymentProviderOfferPersistenceError:
        return RedirectResponse(
            url=(f"/admin/products/{product_id}/edit" "?provider_error=persistence"),
            status_code=303,
        )

    return RedirectResponse(
        url=f"/admin/products/{product_id}/edit?provider_saved={change}",
        status_code=303,
    )


@router.get("/admin/login", response_class=HTMLResponse)
async def admin_login_page(request: Request):
    return render(
        request,
        "admin_login.html",
        {},
        document_lang="en",
    )


@router.post("/admin/login")
async def admin_login(
    request: Request,
    token: str = Form(...),
):
    """
    Stores admin token in cookie after successful validation.

    Business rules:
    - Login is allowed only when provided token matches settings.ADMIN_TOKEN
    - Valid token is stored in cookie for subsequent admin requests

    Side effects:
    - Sets HTTP cookie in response

    Invariants / restrictions:
    - Invalid token returns 403
    """

    if token != settings.ADMIN_TOKEN:
        raise HTTPException(status_code=403, detail="Invalid admin token")

    response = RedirectResponse(
        url="/admin",
        status_code=303,
    )
    response.set_cookie(
        key=ADMIN_COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        secure=settings.APP_ENV == "prod",
        max_age=60 * 60 * 8,
    )
    return response


@admin_router.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(
    request: Request,
):
    return render(
        request,
        "admin_dashboard.html",
        {},
        document_lang="en",
    )


@admin_router.post("/admin/logout")
async def admin_logout():
    """
    Clears admin auth cookie and redirects to admin login page.

    Business rules:
    - Admin session is represented by cookie only
    - Logout must always clear the admin cookie

    Side effects:
    - Removes admin auth cookie from browser

    Invariants / restrictions:
    - Safe to call even if cookie is already missing
    """

    response = RedirectResponse(
        url="/admin/login",
        status_code=303,
    )
    response.delete_cookie("admin_token")
    return response


@router.get("/checkout/{slug}")
def checkout_page(
    slug: str,
    request: Request,
    db: Session = Depends(get_db),
    currency: str | None = Query(default=None),
    consultation: int | None = Query(default=None),
):
    """
    Render checkout page for a sellable product SKU.

    Business rules:
    - Checkout is product-specific.
    - Product is resolved by exact slug.
    - Currency is required, normalized, and selects the matching active price.
    - Consultation in checkout is treated as add-on usage only.

    Side effects:
    - Issues a single-use attempt when a checkout form is shown.

    Invariants / restrictions:
    - Price and amount come only from the selected ProductPrice.
    - Checkout does not infer or fall back to another currency.
    - Payment provider is not selected here.
    - User manually selects payment method on the page.
    """

    normalized_currency = (currency or "").strip().upper()
    if not normalized_currency:
        raise HTTPException(status_code=400, detail="Currency is required")

    bundle_requested = consultation == 1 and settings.BUNDLE_CHECKOUT_ENABLED
    capacity_unavailable = bundle_requested and not consultation_sales_available(db)
    products_repository = ProductsRepository(db)
    product = products_repository.get_by_slug(slug)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    price = products_repository.get_active_price_by_product_and_currency(
        product_id=product.id,
        currency_code=normalized_currency,
    )
    if price is None:
        raise HTTPException(
            status_code=404,
            detail="Active price not found for requested currency",
        )

    package = get_product_package(product.slug)

    addon = None

    if bundle_requested and not capacity_unavailable:
        addon = ServiceAddonRepository.get_active_addon(
            db,
            family_slug=product.family_slug,
            package_code=package,
            service_type="consultation",
            usage_type="addon",
            currency_code=price.currency_code,
        )

    total_amount = price.amount

    if addon is not None:
        total_amount += addon.amount

    return _render_checkout_form(
        request,
        "checkout.html",
        {
            "product": product,
            "addon": addon,
            "price": price,
            "total_amount": total_amount,
            "consultation": consultation == 1,
            "consultation_unavailable": consultation == 1 and addon is None,
            "capacity_unavailable": capacity_unavailable,
            "package": package,
            "lang": get_lang(request),
        },
        available=consultation != 1 or addon is not None,
    )


@router.post("/checkout/{slug}", response_class=HTMLResponse)
def initiate_checkout(
    slug: str,
    request: Request,
    customer_email: str = Form(default=""),
    currency: str = Form(default=""),
    consultation: str = Form(default=""),
    checkout_attempt: str = Form(default=""),
    db: Session = Depends(get_db),
):
    """Initiate provider-hosted checkout from server-owned commerce data."""

    reopen_url = _checkout_reopen_url(request, currency, consultation == "1")
    rejection = _checkout_attempt_rejection(request, checkout_attempt, reopen_url)
    if rejection is not None:
        return rejection

    if consultation not in {"0", "1"}:
        return _render_checkout_result(request, "error", 400, reopen_url)

    try:
        payment_url = initiate_lava_top_product_checkout(
            db,
            product_slug=slug,
            customer_email=customer_email,
            currency=currency,
            include_consultation=consultation == "1",
            purchase_language=get_lang(request),
        )
    except ConsultationCapacityUnavailableError:
        return _render_checkout_result(
            request, "consultation_unavailable", 503, reopen_url
        )
    except CheckoutValidationError:
        return _render_checkout_result(request, "error", 400, reopen_url)
    except ProductReleaseUnavailableError:
        return _render_checkout_result(request, "error", 503, reopen_url)
    except (PaymentCheckoutError, PaymentReconciliationRequiredError):
        return _render_checkout_result(
            request, "error", 503, reopen_url, uncertain=True
        )
    except SQLAlchemyError as exc:
        logger.error("Product checkout persistence failed (%s)", type(exc).__name__)
        return _render_checkout_result(
            request, "error", 503, reopen_url, uncertain=True
        )

    return RedirectResponse(url=payment_url, status_code=303)


def _checkout_reopen_url(
    request: Request, currency: str, consultation: bool = False
) -> str:
    params = {"currency": currency.strip().upper(), "lang": get_lang(request)}
    if consultation:
        params["consultation"] = "1"
    return f"{request.url.path}?{urlencode(params)}"


def _render_checkout_result(
    request: Request,
    state: str,
    status_code: int,
    reopen_url: str,
    *,
    uncertain: bool = False,
) -> HTMLResponse:
    response = render(
        request,
        "payment_result.html",
        {
            "result_state": state,
            "checkout_reopen_url": reopen_url,
            "checkout_uncertain": uncertain,
        },
        status_code=status_code,
    )
    response.headers["Cache-Control"] = "no-store"
    return response


def _render_checkout_form(
    request: Request,
    template: str,
    context: dict,
    *,
    available: bool = True,
) -> HTMLResponse:
    if available:
        context["checkout_attempt"] = request.app.state.checkout_attempts.issue(
            request.url.path
        )
    response = render(request, template, context)
    response.headers["Cache-Control"] = "no-store"
    return response


def _checkout_attempt_rejection(
    request: Request, token: str, reopen_url: str
) -> HTMLResponse | None:
    claim = request.app.state.checkout_attempts.claim(request.url.path, token)
    if claim is CheckoutAttemptClaim.ALREADY_USED:
        return _render_checkout_result(
            request, "checkout_attempt_used", 409, reopen_url, uncertain=True
        )
    if claim is CheckoutAttemptClaim.INVALID:
        return _render_checkout_result(
            request, "checkout_attempt_invalid", 400, reopen_url, uncertain=True
        )
    if claim is CheckoutAttemptClaim.UNAVAILABLE:
        return _render_checkout_result(request, "checkout_busy", 503, reopen_url)
    return None


def _render_consultation_capacity_unavailable(request: Request) -> HTMLResponse:
    return render(
        request,
        "payment_result.html",
        {"result_state": "consultation_unavailable"},
        status_code=503,
    )


@router.get("/consultations", response_class=HTMLResponse)
def consultations_page(request: Request, db: Session = Depends(get_db)):
    capacity_available = consultation_sales_available(db)
    package = "RU" if get_lang(request) == "ru" else "INT"
    offers = [
        offer
        for offer in ServiceAddonRepository.list_consultation_offers(db)
        if offer.family_slug == "smartbudget"
        and offer.package_code == package
        and offer.is_active
        and offer.amount.is_finite()
        and offer.amount > 0
    ]
    standalone = [offer for offer in offers if offer.usage_type == "standalone"]
    offer = standalone[0] if len(standalone) == 1 else None
    addons = [
        addon
        for addon in offers
        if settings.BUNDLE_CHECKOUT_ENABLED
        and capacity_available
        and addon.usage_type == "addon"
        and (offer is None or addon.currency_code == offer.currency_code)
    ]
    can_purchase = False
    if offer is not None and capacity_available:
        try:
            resolve_standalone_consultation_checkout(
                db, service_addon_id=offer.id, currency=offer.currency_code
            )
        except CheckoutValidationError:
            pass
        else:
            can_purchase = True
    return render(
        request,
        "consultations.html",
        {
            "offer": offer,
            "addon": addons[0] if len(addons) == 1 else None,
            "can_purchase": can_purchase,
        },
    )


@router.get("/consultations/checkout/{offer_id}", response_class=HTMLResponse)
def consultation_checkout_page(
    offer_id: int,
    request: Request,
    currency: str = "",
    db: Session = Depends(get_db),
):
    try:
        require_consultation_sales_available(db)
        offer, _ = resolve_standalone_consultation_checkout(
            db, service_addon_id=offer_id, currency=currency
        )
    except ConsultationCapacityUnavailableError:
        return _render_consultation_capacity_unavailable(request)
    except CheckoutValidationError:
        return render(
            request, "payment_result.html", {"result_state": "error"}, status_code=404
        )
    return _render_checkout_form(
        request, "consultation_checkout.html", {"offer": offer}
    )


@router.post("/consultations/checkout/{offer_id}", response_class=HTMLResponse)
def initiate_consultation_checkout(
    offer_id: int,
    request: Request,
    customer_email: str = Form(default=""),
    currency: str = Form(default=""),
    checkout_attempt: str = Form(default=""),
    db: Session = Depends(get_db),
):
    reopen_url = _checkout_reopen_url(request, currency)
    rejection = _checkout_attempt_rejection(request, checkout_attempt, reopen_url)
    if rejection is not None:
        return rejection

    try:
        payment_url = initiate_lava_top_standalone_consultation_checkout(
            db,
            service_addon_id=offer_id,
            customer_email=customer_email,
            currency=currency,
            purchase_language=get_lang(request),
        )
    except ConsultationCapacityUnavailableError:
        return _render_checkout_result(
            request, "consultation_unavailable", 503, reopen_url
        )
    except CheckoutValidationError:
        return _render_checkout_result(request, "error", 400, reopen_url)
    except PaymentReconciliationRequiredError as exc:
        logger.error(
            "Lava.top consultation checkout requires reconciliation provider_invoice_id=%s",
            exc.provider_invoice_id,
        )
    except PaymentCheckoutError:
        pass
    except SQLAlchemyError as exc:
        logger.error(
            "Consultation checkout persistence failed (%s)", type(exc).__name__
        )
    else:
        return RedirectResponse(url=payment_url, status_code=303)
    return _render_checkout_result(request, "error", 503, reopen_url, uncertain=True)


@router.get(PAYMENT_RESULT_PATH, response_class=HTMLResponse)
def payment_result_page(request: Request, db: Session = Depends(get_db)):
    result, email_sent = resolve_lava_top_payment_result(
        db, request.query_params.getlist("invoiceId")
    )
    return render(
        request,
        "payment_result.html",
        {"result_state": result, "email_sent": email_sent, "language_switch_query": ""},
    )


@router.get("/products/{family_slug}/buy")
def product_buy_page(
    family_slug: str,
    request: Request,
    db: Session = Depends(get_db),
):
    """
    Render product family purchase selection page.

    Business rules:
    - family_slug identifies a product family, for example SmartBudget.
    - The page shows only products currently available for sale.
    - If no products are available for this family, return 404.

    Side effects:
    - None. Read-only page rendering.

    Invariants / restrictions:
    - Does not create sales.
    - Does not start payment processing.
    """

    bundles_available = (
        settings.BUNDLE_CHECKOUT_ENABLED and consultation_sales_available(db)
    )
    repository = ProductsRepository(db)
    family_products = repository.list_products_by_family_slug(family_slug)

    if not family_products:
        raise HTTPException(status_code=404, detail="Product family not found")

    product_options = []

    for product, price in family_products:
        package = get_product_package(product.slug)

        consultation_addon = None
        if bundles_available and price is not None:
            consultation_addon = ServiceAddonRepository.get_active_addon(
                db,
                family_slug=product.family_slug,
                package_code=package,
                service_type="consultation",
                usage_type="addon",
                currency_code=price.currency_code,
            )

        product_options.append(
            {
                "product": product,
                "package": package,
                "price": price,
                "consultation_addon": consultation_addon,
            }
        )

    return render(
        request,
        "product_buy.html",
        {
            "product_options": product_options,
            "bundle_checkout_enabled": bundles_available,
            "family_slug": family_slug,
        },
    )


@router.get("/consultation/book/{booking_token}")
def consultation_booking_page(
    booking_token: str,
    request: Request,
    db: Session = Depends(get_db),
):
    """
    Render consultation booking page after backend token validation.

    Business rules:
    - Booking page is accessible only with a valid backend-owned token.
    - Token validation must happen before Calendly access is shown.
    - Invalid, expired, booked, or cancelled entitlements must not show booking UI.

    Side effects:
    - Does not modify the database.
    - Does not create a Calendly booking.

    Invariants/restrictions:
    - Route stays thin and delegates validation to service layer.
    """

    try:
        entitlement = get_valid_consultation_entitlement_by_token(
            db=db,
            booking_token=booking_token,
        )
    except HTTPException as exc:
        return _render_consultation_error(request, exc)

    can_provision = bool(
        settings.SECRET_KEY.strip()
        and (entitlement.calendly_share_uri or (
            settings.CALENDLY_PERSONAL_ACCESS_TOKEN
            and (entitlement.calendly_event_type_uri or settings.CALENDLY_CONSULTATION_EVENT_TYPE_URI)
        ))
    )
    cookie_id = token_hex(16)
    csrf_token = token_hex(32)
    expires_at = entitlement.expires_at
    expires_at = expires_at.astimezone(UTC) if expires_at.tzinfo else expires_at.replace(tzinfo=UTC)
    response = render(
        request,
        "consultation_booking.html",
        {
            "entitlement": entitlement,
            "expires_at": expires_at,
            "can_provision": can_provision,
            "masked_token": f"{booking_token[:8]}...",
            "csrf_cookie_id": cookie_id,
            "csrf_token": csrf_token,
        },
    )
    if can_provision:
        response.set_cookie(
            f"consultation_csrf_{cookie_id}",
            create_csrf_cookie_value(
                cookie_id, csrf_token, context=f"consultation-share-csrf:v1:{booking_token}"
            ),
            max_age=1800,
            path=request.url.path,
            secure=request.url.scheme == "https",
            httponly=True,
            samesite="strict",
        )
    return response


@router.post("/consultation/book/{booking_token}")
def consultation_booking_share(
    booking_token: str,
    request: Request,
    csrf_cookie_id: str = Form(default=""),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
):
    if not settings.SECRET_KEY.strip() or not verify_csrf_token(
        csrf_cookie_id, csrf_token,
        request.cookies.get(f"consultation_csrf_{csrf_cookie_id}"),
        context=f"consultation-share-csrf:v1:{booking_token}",
    ):
        return _render_consultation_error(
            request, HTTPException(403, "Invalid consultation booking form."),
        )
    try:
        url = provision_booking_share(db, booking_token)
    except HTTPException as exc:
        return _render_consultation_error(request, exc)
    except (CalendlyAPIError, ValueError, SQLAlchemyError):
        db.rollback()
        return _render_consultation_error(request, HTTPException(503))
    response = RedirectResponse(url, status_code=303)
    response.delete_cookie(f"consultation_csrf_{csrf_cookie_id}", path=request.url.path)
    return response


@admin_router.get("/admin/consultations")
def admin_consultations_page(
    request: Request,
    status: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    db: Session = Depends(get_db),
):
    """
    Render consultation entitlement admin page.

    Business rules:
    - Due available entitlements are persisted as expired before listing.
    - Consultation lifecycle must remain observable operationally.

    Side effects:
    - Commits lazy expiration reconciliation for due available entitlements.

    Invariants/restrictions:
    - The entitlement service owns lifecycle transition rules.
    """

    page_size = 50
    offset = (page - 1) * page_size

    try:
        expire_due_consultation_entitlements(db)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise

    entitlements_page = get_consultation_entitlements(
        db=db,
        status=status,
        limit=page_size + 1,
        offset=offset,
    )

    has_next = len(entitlements_page) > page_size
    entitlements = entitlements_page[:page_size]

    lang = get_lang(request)
    entitlements_count = len(entitlements)

    return templates.TemplateResponse(
        request=request,
        name="admin_consultation_entitlements.html",
        context={
            "entitlements": entitlements,
            "lang": lang,
            "t": lambda key: t(lang, key),
            "document_lang": "en",
            "selected_status": status,
            "entitlements_count": entitlements_count,
            "page": page,
            "page_size": page_size,
            "has_next": has_next,
        },
    )


@admin_router.get("/admin/consultation-offers")
def admin_consultation_offers_page(
    request: Request,
    db: Session = Depends(get_db),
):
    capacity = get_consultation_capacity(db)
    csrf_cookie_id = csrf_token = ""
    if capacity is not None and settings.SECRET_KEY.strip():
        csrf_cookie_id, csrf_token = token_hex(16), token_hex(32)
    response = render(
        request,
        "admin_consultation_offers.html",
        {
            "offers": list_consultation_offers(db),
            "capacity": capacity,
            "capacity_action": CAPACITY_ADMIN_ACTION,
            "csrf_cookie_id": csrf_cookie_id,
            "csrf_token": csrf_token,
        },
        document_lang="en",
    )
    response.headers["Cache-Control"] = "no-store"
    if csrf_token:
        response.set_cookie(
            f"capacity_csrf_{csrf_cookie_id}",
            create_csrf_cookie_value(
                csrf_cookie_id, csrf_token, context=CAPACITY_CSRF_CONTEXT
            ),
            path=CAPACITY_ADMIN_ACTION,
            max_age=900,
            httponly=True,
            secure=settings.APP_ENV == "prod" or request.url.scheme == "https",
            samesite="strict",
        )
    return response


@admin_router.post(CAPACITY_ADMIN_ACTION)
def admin_update_consultation_capacity(
    request: Request,
    action: str = Form(...),
    csrf_cookie_id: str = Form(default=""),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
):
    cookie_name = f"capacity_csrf_{csrf_cookie_id}"
    if not settings.SECRET_KEY.strip() or not verify_csrf_token(
        csrf_cookie_id,
        csrf_token,
        request.cookies.get(cookie_name),
        context=CAPACITY_CSRF_CONTEXT,
    ):
        raise HTTPException(status_code=403, detail="Invalid capacity form")
    if action not in {"suspend", "resume"}:
        raise HTTPException(status_code=400, detail="Invalid capacity action")
    try:
        set_consultation_sales_suspended(db, suspended=action == "suspend")
    except ConsultationCapacityUnavailableError as exc:
        raise HTTPException(status_code=503, detail="Capacity state unavailable") from exc
    response = RedirectResponse(url="/admin/consultation-offers", status_code=303)
    response.delete_cookie(cookie_name, path=CAPACITY_ADMIN_ACTION)
    return response


@admin_router.get("/admin/consultation-offers/new")
def admin_consultation_offer_new_page(
    request: Request,
    db: Session = Depends(get_db),
):
    return render(
        request,
        "admin_consultation_offer_form.html",
        {
            "offer": None,
            "options": get_consultation_offer_form_options(db),
            "form_action": "/admin/consultation-offers/new",
            "page_title": "Create consultation offer",
        },
        document_lang="en",
    )


@admin_router.post("/admin/consultation-offers/new")
def admin_consultation_offer_create(
    db: Session = Depends(get_db),
    family_slug: str = Form(...),
    package_code: str = Form(...),
    usage_type: str = Form(...),
    currency_code: str = Form(...),
    name: str = Form(...),
    amount: Decimal = Form(...),
    status: str = Form(default=""),
):
    try:
        if status not in {"active", "inactive"}:
            raise ConsultationOfferInputError("Select a valid offer status.")
        create_consultation_offer(
            db,
            family_slug=family_slug,
            package_code=package_code,
            service_type="consultation",
            usage_type=usage_type,
            currency_code=currency_code,
            name=name,
            amount=amount,
            is_active=status == "active",
        )
    except ConsultationOfferInputError:
        return RedirectResponse(
            url="/admin/consultation-offers/new?error=invalid_input",
            status_code=303,
        )
    except ConsultationOfferPersistenceError:
        return RedirectResponse(
            url="/admin/consultation-offers/new?error=persistence",
            status_code=303,
        )

    return RedirectResponse(url="/admin/consultation-offers", status_code=303)


@admin_router.get("/admin/consultation-offers/{offer_id}/edit")
def admin_consultation_offer_edit_page(
    offer_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    try:
        offer = get_consultation_offer(db, offer_id)
    except ConsultationOfferNotFoundError:
        raise HTTPException(status_code=404) from None

    return render(
        request,
        "admin_consultation_offer_form.html",
        {
            "offer": offer,
            "options": get_consultation_offer_form_options(db),
            "form_action": f"/admin/consultation-offers/{offer_id}/edit",
            "page_title": "Edit consultation offer",
        },
        document_lang="en",
    )


@admin_router.post("/admin/consultation-offers/{offer_id}/edit")
def admin_consultation_offer_update(
    offer_id: int,
    db: Session = Depends(get_db),
    name: str = Form(...),
    amount: Decimal = Form(...),
    status: str = Form(default=""),
):
    try:
        if status not in {"active", "inactive"}:
            raise ConsultationOfferInputError("Select a valid offer status.")
        update_consultation_offer(
            db,
            offer_id=offer_id,
            name=name,
            amount=amount,
            is_active=status == "active",
        )
    except ConsultationOfferNotFoundError:
        raise HTTPException(status_code=404) from None
    except ConsultationOfferInputError:
        return RedirectResponse(
            url=f"/admin/consultation-offers/{offer_id}/edit?error=invalid_input",
            status_code=303,
        )
    except ConsultationOfferPersistenceError:
        return RedirectResponse(
            url=f"/admin/consultation-offers/{offer_id}/edit?error=persistence",
            status_code=303,
        )

    return RedirectResponse(url="/admin/consultation-offers", status_code=303)


@admin_router.get("/admin/sales")
async def admin_sales_list(
    request: Request,
    status: str | None = Query(default=None),
    customer_email: str | None = Query(default=None),
    item_type: str | None = Query(default=None),
    email_result: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    db: Session = Depends(get_db),
):
    page_size = 50
    offset = (page - 1) * page_size

    sales_page = list_admin_sales(
        db=db,
        status=status,
        customer_email=customer_email,
        item_type=item_type,
        limit=page_size + 1,
        offset=offset,
    )

    has_next = len(sales_page) > page_size
    now = datetime.now(UTC)
    sales = [
        (sale, describe_admin_payment(sale, outcome, conflict, now=now))
        for sale, outcome, conflict in sales_page[:page_size]
    ]

    return render(
        request,
        "admin_sales_list.html",
        {
            "sales": sales,
            "selected_status": "commercial" if status is None else status or "all",
            "selected_customer_email": customer_email,
            "selected_item_type": item_type,
            "email_result": email_result,
            "page": page,
            "page_size": page_size,
            "has_next": has_next,
        },
        document_lang="en",
    )


@admin_router.get("/admin/sales/{sale_id}", response_class=HTMLResponse)
async def admin_sale_detail(
    request: Request,
    sale_id: int,
    refund_result: str | None = Query(default=None),
    recovery_result: str | None = Query(default=None),
    disposition_result: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    try:
        sale = get_refund_sale_for_admin(db, sale_id)
    except RefundNotFoundError:
        raise HTTPException(status_code=404, detail="Sale not found") from None

    refund_window = None
    if sale.payment_status == PaymentStatus.PAID and any(
        item.item_type == SaleItemType.PRODUCT for item in sale.items
    ):
        refund_window = assess_voluntary_refund_window(sale.paid_at)

    consultations = [
        item.consultation_entitlement
        for item in sale.items
        if item.consultation_entitlement
    ]
    unresolved = unresolved_consultation_dispositions(sale, consultations)
    refund_request_statuses = list_sale_refund_request_statuses(db, sale_id)
    disposition_form_ids = {
        entitlement.id
        for entitlement in consultations
        if sale.payment_status in (PaymentStatus.PAID, PaymentStatus.REFUNDED)
        and has_meeting_for_disposition(entitlement)
        and entitlement.cancellation.verified_at is None
    }
    disposition_csrf = {}
    if settings.SECRET_KEY.strip():
        disposition_csrf = {
            entitlement_id: (token_hex(16), token_hex(32))
            for entitlement_id in disposition_form_ids
        }

    recovery, recovery_ineligible, recovery_prepare_blocked = recovery_admin_state(db, sale)
    recovery_csrf_id = recovery_csrf_token = ""
    refund_csrf_id = refund_csrf_token = ""
    if recovery_ineligible is None and settings.SECRET_KEY.strip():
        recovery_csrf_id, recovery_csrf_token = token_hex(16), token_hex(32)
    if sale.payment_status == PaymentStatus.PAID and settings.SECRET_KEY.strip():
        refund_csrf_id, refund_csrf_token = token_hex(16), token_hex(32)
    response = render(
        request,
        "admin_sale_detail.html",
        {
            "sale": sale,
            "refund_result": refund_result,
            "refund_request_statuses": refund_request_statuses,
            "utc": UTC,
            "disposition_result": disposition_result,
            "disposition_form_ids": disposition_form_ids,
            "disposition_csrf": disposition_csrf,
            "refund_window": refund_window,
            "unresolved": unresolved,
            "allow_disposition_exception": bool(unresolved)
            and all(disposition_unavailable(value) for value in unresolved),
            "refund_csrf_id": refund_csrf_id,
            "refund_csrf_token": refund_csrf_token,
            "alternative_exception_reasons": ALTERNATIVE_DISPOSITION_EXCEPTION_REASONS,
            "recovery": recovery,
            "recovery_result": recovery_result,
            "recovery_ineligible": recovery_ineligible,
            "recovery_prepare_blocked": recovery_prepare_blocked,
            "recovery_csrf_id": recovery_csrf_id,
            "recovery_csrf_token": recovery_csrf_token,
            "recovery_verification_methods": VERIFICATION_METHODS,
            "recovery_verification_confirmation": VERIFY_CONFIRMATION,
            "recovery_reason_max_length": MAX_REASON_LENGTH,
        },
        document_lang="en",
    )
    response.headers["Cache-Control"] = "no-store"
    for entitlement_id, (cookie_id, token) in disposition_csrf.items():
        response.set_cookie(
            f"consultation_disposition_csrf_{cookie_id}",
            create_csrf_cookie_value(
                cookie_id,
                token,
                context=CONSULTATION_DISPOSITION_CSRF_CONTEXT.format(
                    sale_id=sale_id, entitlement_id=entitlement_id
                ),
            ),
            path=CONSULTATION_DISPOSITION_PATH.format(
                sale_id=sale_id, entitlement_id=entitlement_id
            ),
            max_age=900,
            httponly=True,
            secure=settings.APP_ENV == "prod" or request.url.scheme == "https",
            samesite="strict",
        )
    if refund_csrf_token:
        response.set_cookie(
            f"refund_operation_csrf_{refund_csrf_id}",
            create_csrf_cookie_value(
                refund_csrf_id,
                refund_csrf_token,
                context=f"refund-operation-csrf:v1:{sale_id}",
            ),
            path=f"/admin/sales/{sale_id}/refund",
            max_age=900,
            httponly=True,
            secure=settings.APP_ENV == "prod" or request.url.scheme == "https",
            samesite="strict",
        )
    if recovery_csrf_token:
        response.set_cookie(
            f"recovery_csrf_{recovery_csrf_id}",
            create_csrf_cookie_value(
                recovery_csrf_id,
                recovery_csrf_token,
                context=f"purchase-access-recovery:v1:{sale_id}",
            ),
            path=f"/admin/sales/{sale_id}/purchase-access",
            max_age=900,
            httponly=True,
            secure=settings.APP_ENV == "prod" or request.url.scheme == "https",
            samesite="strict",
        )
    return response


def _require_recovery_csrf(request: Request, sale_id: int, cookie_id: str, token: str) -> None:
    if not settings.SECRET_KEY.strip() or not verify_csrf_token(
        cookie_id,
        token,
        request.cookies.get(f"recovery_csrf_{cookie_id}"),
        context=f"purchase-access-recovery:v1:{sale_id}",
    ):
        raise HTTPException(status_code=403, detail="Invalid purchase recovery form")


@admin_router.post("/admin/sales/{sale_id}/purchase-access/prepare")
def admin_prepare_purchase_access(
    sale_id: int,
    request: Request,
    csrf_id: str = Form(default=""),
    csrf_token: str = Form(default=""),
    expected_recovery_id: int = Form(default=0, ge=0),
    verification: str = Form(default=""),
    verification_method: str = Form(default=""),
    reason: str = Form(default=""),
    corrected_email: str = Form(default=""),
    db: Session = Depends(get_db),
):
    _require_recovery_csrf(request, sale_id, csrf_id, csrf_token)
    try:
        result = prepare_purchase_access_recovery(
            db,
            sale_id=sale_id,
            request_id=csrf_id,
            expected_recovery_id=expected_recovery_id,
            verification=verification,
            verification_method=verification_method,
            reason=reason,
            corrected_email=corrected_email,
        )
    except RecoveryInputError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RecoveryConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return RedirectResponse(f"/admin/sales/{sale_id}?recovery_result={result}", status_code=303)


@admin_router.post("/admin/sales/{sale_id}/purchase-access/send")
def admin_send_purchase_access(
    sale_id: int,
    request: Request,
    recovery_id: int = Form(..., ge=1),
    expected_attempt_count: int = Form(..., ge=0),
    csrf_id: str = Form(default=""),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
):
    _require_recovery_csrf(request, sale_id, csrf_id, csrf_token)
    try:
        result = send_purchase_access_recovery(
            db,
            sale_id=sale_id,
            recovery_id=recovery_id,
            expected_attempt_count=expected_attempt_count,
        )
    except RecoveryConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return RedirectResponse(f"/admin/sales/{sale_id}?recovery_result={result}", status_code=303)


def _require_refund_operation_csrf(
    request: Request, sale_id: int, cookie_id: str, token: str
) -> None:
    if not settings.SECRET_KEY.strip() or not verify_csrf_token(
        cookie_id,
        token,
        request.cookies.get(f"refund_operation_csrf_{cookie_id}"),
        context=f"refund-operation-csrf:v1:{sale_id}",
    ):
        raise HTTPException(status_code=403, detail="Invalid refund form")


@admin_router.post("/admin/sales/{sale_id}/refund/start")
async def admin_start_full_refund(
    sale_id: int,
    request: Request,
    confirmation: str = Form(...),
    csrf_id: str = Form(default=""),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
):
    _require_refund_operation_csrf(request, sale_id, csrf_id, csrf_token)
    if confirmation != "start_full_refund":
        raise HTTPException(status_code=400, detail="Explicit confirmation required")
    try:
        operation = start_full_refund(db, sale_id=sale_id)
    except RefundNotFoundError:
        raise HTTPException(status_code=404, detail="Sale not found") from None
    except RefundEligibilityError:
        return RedirectResponse(
            url=f"/admin/sales/{sale_id}?refund_result=ineligible", status_code=303
        )
    except RefundPersistenceError:
        return RedirectResponse(
            url=f"/admin/sales/{sale_id}?refund_result=persistence_error",
            status_code=303,
        )
    return RedirectResponse(
        url=f"/admin/sales/{sale_id}?refund_result={operation.status}",
        status_code=303,
    )


@admin_router.post("/admin/sales/{sale_id}/refund/confirm")
def admin_confirm_full_refund(
    sale_id: int,
    request: Request,
    acknowledgement: str = Form(...),
    disposition_exception: str = Form(default=""),
    disposition_exception_reason: str = Form(default=""),
    csrf_id: str = Form(default=""),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
):
    _require_refund_operation_csrf(request, sale_id, csrf_id, csrf_token)
    if acknowledgement != "verified_full_refund_in_lava_top":
        raise HTTPException(status_code=400, detail="Explicit acknowledgement required")
    return _confirm_admin_refund(
        db,
        sale_id=sale_id,
        provider_refund_verified=True,
        disposition_exception=disposition_exception,
        disposition_exception_reason=disposition_exception_reason,
    )


@admin_router.post("/admin/sales/{sale_id}/refund/confirm-alternative")
def admin_confirm_alternative_refund(
    sale_id: int,
    request: Request,
    customer_agreed: str = Form(default=""),
    transfer_verified: str = Form(default=""),
    evidence_retained: str = Form(default=""),
    original_refund_not_executed: str = Form(default=""),
    disposition_exception: str = Form(default=""),
    disposition_exception_reason: str = Form(default=""),
    csrf_id: str = Form(default=""),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
):
    _require_refund_operation_csrf(request, sale_id, csrf_id, csrf_token)
    return _confirm_admin_refund(
        db,
        sale_id=sale_id,
        alternative_verification=AlternativeRefundVerification(
            customer_agreed=customer_agreed == "yes",
            transfer_verified=transfer_verified == "yes",
            evidence_retained=evidence_retained == "yes",
            original_refund_not_executed=original_refund_not_executed == "yes",
        ),
        disposition_exception=disposition_exception,
        disposition_exception_reason=disposition_exception_reason,
    )


def _confirm_admin_refund(
    db: Session,
    *,
    sale_id: int,
    disposition_exception: str,
    disposition_exception_reason: str,
    provider_refund_verified: bool = False,
    alternative_verification: AlternativeRefundVerification | None = None,
) -> RedirectResponse:
    try:
        result = confirm_full_refund(
            db,
            sale_id=sale_id,
            provider_refund_verified=provider_refund_verified,
            alternative_verification=alternative_verification,
            disposition_exception_acknowledged=disposition_exception
            == "verify_unavailable",
            disposition_exception_reason=disposition_exception_reason,
        )
    except RefundVerificationRequiredError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RefundNotFoundError:
        raise HTTPException(status_code=404, detail="Refund not found") from None
    except RefundConflictError:
        return RedirectResponse(
            url=f"/admin/sales/{sale_id}?refund_result=conflict", status_code=303
        )
    except RefundPersistenceError:
        return RedirectResponse(
            url=f"/admin/sales/{sale_id}?refund_result=persistence_error",
            status_code=303,
        )
    return RedirectResponse(
        url=f"/admin/sales/{sale_id}?refund_result={result.result.value}",
        status_code=303,
    )


@admin_router.post(CONSULTATION_DISPOSITION_PATH)
def admin_check_consultation_disposition(
    sale_id: int,
    entitlement_id: int,
    request: Request,
    csrf_id: str = Form(default=""),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
):
    if not settings.SECRET_KEY.strip() or not verify_csrf_token(
        csrf_id,
        csrf_token,
        request.cookies.get(f"consultation_disposition_csrf_{csrf_id}"),
        context=CONSULTATION_DISPOSITION_CSRF_CONTEXT.format(
            sale_id=sale_id, entitlement_id=entitlement_id
        ),
    ):
        raise HTTPException(status_code=403, detail="Invalid consultation disposition form")

    try:
        result = check_consultation_cancellation_result(db, sale_id, entitlement_id)
    except SQLAlchemyError:
        result_code = "persistence_error"
    else:
        result_code = result.value if result is not None else "not_recorded"
    return RedirectResponse(
        f"/admin/sales/{sale_id}?disposition_result={result_code}", status_code=303
    )


@admin_router.post("/admin/sales/{sale_id}/purchase-email/retry")
async def admin_purchase_email_retry(
    sale_id: int,
    db: Session = Depends(get_db),
):
    result = deliver_purchase_email_after_payment_commit(db, sale_id=sale_id)
    return RedirectResponse(
        url=f"/admin/sales?email_result={result.value}",
        status_code=303,
    )


@admin_router.post("/admin/sales/{sale_id}/purchase-email/authorize-resend")
async def admin_purchase_email_authorize_resend(
    sale_id: int,
    authorization: str = Form(...),
    db: Session = Depends(get_db),
):
    if authorization != "provider_confirmed_not_sent":
        raise HTTPException(status_code=400, detail="Explicit authorization required")
    result = authorize_reconciliation_resend(
        db,
        sale_id=sale_id,
        provider_confirmed_not_sent=True,
    )
    return RedirectResponse(
        url=f"/admin/sales?email_result={result.value}",
        status_code=303,
    )


@admin_router.get(
    "/products/{product_id}/releases/new",
    response_class=HTMLResponse,
)
def admin_product_release_new(
    request: Request,
    product_id: int,
    db: Session = Depends(get_db),
):
    """
    Render the upload release form.
    Business rules:
    - Product release upload is a separate admin workflow.
    - New releases are created as inactive release candidates.
    Side effects:
    - None.
    Invariants/restrictions:
    - Does not upload files.
    - Does not create ProductRelease records.
    - Does not publish releases.
    """
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    release_service = ProductReleaseService(db)
    releases = release_service.list_releases_by_product_id(product_id)

    latest_release = releases[0] if releases else None

    product_slug = str(product.slug)
    package = get_product_package(product_slug)

    return render(
        request,
        "admin_product_release_form.html",
        {
            "product": product,
            "product_id": product_id,
            "package": package,
            "latest_release": latest_release,
        },
        document_lang="en",
    )


@admin_router.post("/products/{product_id}/releases/new")
def admin_product_release_create(
    request: Request,
    product_id: int,
    version: str = Form(...),
    release_notes: str = Form(""),
    release_file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Upload a product release file and create an inactive release candidate.

    Business rules:
    - Release version belongs to ProductRelease, not Product.
    - Uploaded releases are inactive until explicitly published.

    Side effects:
    - Uploads the release file to Cloudflare R2.
    - Creates a ProductRelease record.

    Invariants/restrictions:
    - Product must exist.
    - Release version format is validated by ProductReleaseService.
    """

    release_service = ProductReleaseService(db)
    try:
        release_service.upload_release(
            product_id=product_id,
            version=version,
            release_notes=release_notes,
            original_filename=release_file.filename,
            file_obj=release_file.file,
            max_bytes=settings.PRODUCT_RELEASE_MAX_UPLOAD_BYTES,
        )
    except ReleaseArchiveTooLargeError:
        display_limit = _format_release_upload_limit(
            settings.PRODUCT_RELEASE_MAX_UPLOAD_BYTES
        )
        return _render_product_release_upload_error(
            request=request,
            db=db,
            product_id=product_id,
            error_code="validation_failed",
            status_code=413,
            validation_message=(f"Release archive exceeds the {display_limit} limit."),
            submitted_version=version,
            submitted_release_notes=release_notes,
        )
    except ReleaseProductNotFoundError:
        raise HTTPException(status_code=404, detail="Product not found")
    except ReleaseUploadValidationError as exc:
        return _render_product_release_upload_error(
            request=request,
            db=db,
            product_id=product_id,
            error_code="validation_failed",
            status_code=400,
            validation_message=exc.detail,
            submitted_version=version,
            submitted_release_notes=release_notes,
        )
    except ReleaseConflictError:
        return _render_product_release_upload_error(
            request=request,
            db=db,
            product_id=product_id,
            error_code="release_conflict",
            status_code=409,
        )
    except ReleaseStorageUnavailableError:
        return _render_product_release_upload_error(
            request=request,
            db=db,
            product_id=product_id,
            error_code="storage_unavailable",
            status_code=503,
        )
    except ReleasePersistenceError:
        return _render_product_release_upload_error(
            request=request,
            db=db,
            product_id=product_id,
            error_code="persistence_failed",
            status_code=500,
        )
    except ReleaseReconciliationRequiredError as exc:
        return _render_product_release_upload_error(
            request=request,
            db=db,
            product_id=product_id,
            error_code="reconciliation_required",
            status_code=500,
            operation_id=exc.operation_id,
        )

    return RedirectResponse(
        url=f"/products/{product_id}/releases",
        status_code=303,
    )


@admin_router.get("/products/{product_id}/releases")
def admin_product_releases(
    request: Request,
    product_id: int,
    db: Session = Depends(get_db),
):
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    release_service = ProductReleaseService(db)
    releases = release_service.list_releases_by_product_id(product_id)
    product_slug = str(product.slug)
    package = get_product_package(product_slug)

    return render(
        request,
        "admin_product_releases.html",
        {
            "product": product,
            "product_id": product_id,
            "releases": releases,
            "package": package,
            "publication_succeeded": request.query_params.get("published") == "1",
        },
        document_lang="en",
    )


@admin_router.post("/products/{product_id}/releases/{release_id}/publish")
def admin_product_release_publish(
    request: Request,
    product_id: int,
    release_id: int,
    db: Session = Depends(get_db),
):
    release_service = ProductReleaseService(db)
    try:
        release_service.publish_release(release_id, product_id=product_id)
    except ReleaseNotFoundError:
        raise HTTPException(status_code=404, detail="Product release not found")
    except ReleaseStorageUnavailableError:
        return _render_product_release_publication_error(
            request=request,
            db=db,
            product_id=product_id,
            error_code="storage_unavailable",
            status_code=503,
        )
    except ReleaseReconciliationRequiredError:
        return _render_product_release_publication_error(
            request=request,
            db=db,
            product_id=product_id,
            error_code="verification_failed",
            status_code=409,
        )
    except ReleasePublicationConflictError:
        return _render_product_release_publication_error(
            request=request,
            db=db,
            product_id=product_id,
            error_code="publication_conflict",
            status_code=409,
        )

    return RedirectResponse(
        url=f"/products/{product_id}/releases?published=1",
        status_code=303,
    )


# *** *** *** *** *** *** *** *** *** ***
@router.get("/refund-request", response_class=HTMLResponse)
def refund_request_page(request: Request):
    return _render_refund_request_form(request)


def _render_refund_request_form(
    request: Request,
    *,
    error_key: str | None = None,
    status_code: int = 200,
    submission_token: str | None = None,
):
    if not submission_token or not SUBMISSION_TOKEN_PATTERN.fullmatch(
        submission_token
    ):
        submission_token = token_hex(32)

    csrf_cookie_id = token_hex(16)
    csrf_token = token_hex(32)

    response = render(
        request,
        "refund_request.html",
        {
            "max_message_length": MAX_MESSAGE_LENGTH,
            "submission_token": submission_token,
            "csrf_cookie_id": csrf_cookie_id,
            "csrf_token": csrf_token,
            "error_key": error_key,
        },
        status_code=status_code,
    )

    response.set_cookie(
        key=f"refund_csrf_{csrf_cookie_id}",
        value=create_csrf_cookie_value(csrf_cookie_id, csrf_token),
        max_age=1800,
        path="/refund-request",
        httponly=True,
        secure=settings.APP_ENV == "prod",
        samesite="lax",
    )

    response.headers["Cache-Control"] = "no-store"
    return response


@router.get("/refund-request/received", response_class=HTMLResponse)
def refund_request_received(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("refund_request_receipt", "")
    if not SUBMISSION_TOKEN_PATTERN.fullmatch(token):
        return _render_refund_request_form(request)
    refund_request = find_refund_request_by_token(db, token)
    if refund_request is None:
        return _render_refund_request_form(request)
    response = render(
        request,
        "refund_request.html",
        {
            "submitted": True,
            "acknowledgement": refund_request_acknowledgement(
                refund_request.language, refund_request.composition
            ),
        },
        language=refund_request.language,
    )
    response.headers["Cache-Control"] = "no-store"
    return response


@router.post("/refund-request", response_class=HTMLResponse)
def post_refund_request(
    request: Request,
    email: str = Form(default=""),
    purchase_reference: str = Form(default=""),
    message: str = Form(default=""),
    submission_token: str = Form(default=""),
    db: Session = Depends(get_db),
    csrf_cookie_id: str = Form(default=""),
    csrf_token: str = Form(default=""),
):
    csrf_cookie_value = (
        request.cookies.get(f"refund_csrf_{csrf_cookie_id}")
        if csrf_cookie_id
        else None
    )

    if not verify_csrf_token(
        csrf_cookie_id,
        csrf_token,
        csrf_cookie_value,
    ):
        return _render_refund_request_form(
            request,
            error_key="refund_request_invalid_submission",
            status_code=400,
        )

    lang = get_lang(request)
    try:
        receipt_language = submit_refund_request(
            db, email=email, reference=purchase_reference, message=message, language=lang,
            submission_token=submission_token,
        )
    except RefundRequestValidationError as exc:
        error_key, status_code = str(exc), 400
    except RefundRequestPersistenceError:
        return _render_refund_request_form(
            request,
            error_key="refund_request_unavailable",
            status_code=503,
            submission_token=submission_token,
        )
    else:
        response = RedirectResponse(
            f"/refund-request/received?lang={receipt_language}", status_code=303
        )
        response.set_cookie(
            "refund_request_receipt",
            submission_token,
            max_age=600,
            path="/refund-request/received",
            httponly=True,
            secure=settings.APP_ENV == "prod",
            samesite="lax",
        )
        response.delete_cookie(
            key=f"refund_csrf_{csrf_cookie_id}",
            path="/refund-request",
            secure=settings.APP_ENV == "prod",
            httponly=True,
            samesite="lax",
        )
        response.headers["Cache-Control"] = "no-store"
        return response
    return _render_refund_request_form(
        request, error_key=error_key, status_code=status_code,
    )


@admin_router.get("/admin/refund-requests", response_class=HTMLResponse)
def admin_refund_requests(
    request: Request, page: int = Query(1, ge=1, le=1_000_000),
    db: Session = Depends(get_db),
):
    page_size = 50
    requests = list_refund_requests(db, offset=(page - 1) * page_size, limit=page_size + 1)
    entries = requests[:page_size]
    now = datetime.now(UTC)
    submitted_at = {
        entry.id: (
            entry.submitted_at.replace(tzinfo=UTC)
            if entry.submitted_at.tzinfo is None
            else entry.submitted_at.astimezone(UTC)
        )
        for entry in entries
    }
    csrf_cookie_id = csrf_token = ""
    if settings.SECRET_KEY.strip() and any(entry.status != "closed" for entry in entries):
        csrf_cookie_id, csrf_token = token_hex(16), token_hex(32)
    response = render(
        request, "admin_refund_requests.html",
        {
            "requests": entries, "page": page,
            "has_next": len(requests) > page_size,
            "submitted_at": submitted_at,
            "gmail_drafts": {entry.id: gmail_refund_drafts(entry) for entry in entries},
            "csrf_cookie_id": csrf_cookie_id,
            "csrf_token": csrf_token,
            "utc": UTC,
            "ages_hours": {
                entry.id: max(0, int((now - submitted_at[entry.id]).total_seconds() // 3600))
                for entry in entries
            },
        },
        document_lang="en",
    )
    response.headers["Cache-Control"] = "private, no-store"
    if csrf_token:
        response.set_cookie(
            f"refund_request_admin_csrf_{csrf_cookie_id}",
            create_csrf_cookie_value(
                csrf_cookie_id, csrf_token, context=REFUND_REQUEST_ADMIN_CSRF_CONTEXT
            ),
            path="/admin/refund-requests",
            max_age=900,
            httponly=True,
            secure=settings.APP_ENV == "prod" or request.url.scheme == "https",
            samesite="strict",
        )
    return response


@admin_router.post("/admin/refund-requests/{request_id}/{action}")
def admin_record_refund_request_action(
    request_id: int,
    action: RefundRequestAction,
    request: Request,
    page: int = Query(1, ge=1, le=1_000_000),
    csrf_cookie_id: str = Form(default=""),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
):
    if not settings.SECRET_KEY.strip() or not verify_csrf_token(
        csrf_cookie_id,
        csrf_token,
        request.cookies.get(f"refund_request_admin_csrf_{csrf_cookie_id}"),
        context=REFUND_REQUEST_ADMIN_CSRF_CONTEXT,
    ):
        raise HTTPException(status_code=403, detail="Invalid refund request action form")

    try:
        record_refund_request_action(db, request_id=request_id, action=action)
    except RefundRequestNotFoundError:
        raise HTTPException(status_code=404, detail="Refund request not found") from None
    except RefundRequestConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
    except RefundRequestPersistenceError:
        raise HTTPException(
            status_code=503, detail="Could not record refund request action"
        ) from None
    return RedirectResponse(
        url=f"/admin/refund-requests?page={page}#refund-request-{request_id}",
        status_code=303,
    )


router.include_router(admin_router)
