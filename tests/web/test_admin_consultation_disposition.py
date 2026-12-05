from datetime import UTC, datetime, timedelta
from unittest.mock import Mock

import pytest
from sqlalchemy.exc import SQLAlchemyError

import app.services.consultation_cancellation_service as cancellation_service
import tests.services.test_consultation_entitlement_service as entitlement_tests
from app.core.config import settings
from app.dependencies import ADMIN_COOKIE_NAME
from app.models.refund_request import RefundRequest
from app.web import routes


@pytest.fixture
def consultation(db_session, monkeypatch):
    monkeypatch.setattr(settings, "SECRET_KEY", "test-consultation-disposition-csrf")
    entitlement = entitlement_tests.create_test_consultation_entitlement(db_session)
    now = datetime.now(UTC)
    entitlement.status = "booked"
    entitlement.booked_at = now
    entitlement.provider_event_uri = "https://api.calendly.com/scheduled_events/TEST"
    entitlement.provider_invitee_uri = entitlement.provider_event_uri + "/invitees/TEST"
    cancellation_service.close_consultation_access(entitlement, now)
    db_session.commit()
    return entitlement


def disposition_form(client, consultation):
    sale_url = f"/admin/sales/{consultation.sale_item.sale_id}"
    post_url = f"{sale_url}/consultations/{consultation.id}/disposition"
    page = client.get(sale_url)
    assert page.status_code == 200
    csrf_id, csrf_token = page.context["disposition_csrf"][consultation.id]
    return page, post_url, {"csrf_id": csrf_id, "csrf_token": csrf_token}


@pytest.mark.parametrize(
    ("outcomes", "result", "message", "cancel_count"),
    [
        (
            ["active", "cancelled"],
            "cancelled",
            "Calendly confirmed the meeting was cancelled after the cancellation request.",
            1,
        ),
        (
            ["cancelled"],
            "already_cancelled",
            "Verified that the meeting was already cancelled in Calendly.",
            0,
        ),
        (["elapsed"], "elapsed", "Verified that the meeting has elapsed.", 0),
        (
            ["provider_unavailable"],
            "unresolved",
            "The meeting disposition could not be verified.",
            0,
        ),
    ],
)
def test_admin_disposition_records_result_and_redirects(
    auth_client,
    db_session,
    consultation,
    monkeypatch,
    outcomes,
    result,
    message,
    cancel_count,
):
    sale_url = f"/admin/sales/{consultation.sale_item.sale_id}"
    _, post_url, fields = disposition_form(auth_client, consultation)
    verify = Mock(
        side_effect=[(outcome, "/scheduled_events/TEST", None) for outcome in outcomes]
    )
    cancel = Mock()
    monkeypatch.setattr(cancellation_service, "_verify_meeting", verify)
    monkeypatch.setattr(cancellation_service, "api_request", cancel)

    response = auth_client.post(post_url, data=fields, follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == f"{sale_url}?disposition_result={result}"
    assert message in auth_client.get(response.headers["location"]).text
    assert verify.call_count == len(outcomes)
    assert cancel.call_count == cancel_count
    db_session.refresh(consultation.cancellation)
    assert consultation.cancellation.provider_outcome == outcomes[-1]


@pytest.mark.parametrize(
    ("outcome", "expected_result", "message"),
    [
        (
            "in_progress",
            cancellation_service.ConsultationDispositionCheck.IN_PROGRESS,
            "The meeting is in progress. Review its disposition after it ends.",
        ),
        (
            "replacement_pending",
            cancellation_service.ConsultationDispositionCheck.REPLACEMENT_PENDING,
            "Review the replacement in Calendly and wait for reconciliation before confirming an ordinary refund.",
        ),
    ],
)
def test_admin_disposition_reports_pending_meeting_verification(
    auth_client,
    db_session,
    consultation,
    monkeypatch,
    outcome,
    expected_result,
    message,
):
    now = datetime.now(UTC)
    base = cancellation_service.CALENDLY_API_BASE_URL
    consultation.calendly_event_type_uri = base + "/event_types/TEST"
    sale_url = f"/admin/sales/{consultation.sale_item.sale_id}"
    original_path = consultation.provider_event_uri.removeprefix(base)
    db_session.commit()

    rescheduled = outcome == "replacement_pending"
    checked_paths = [original_path]
    if rescheduled:
        # The check follows three successors. The last still points to a replacement.
        checked_paths.extend(f"/scheduled_events/SUCCESSOR-{n}" for n in range(1, 4))
    invitee_paths = [path + "/invitees/TEST" for path in checked_paths]
    successor_paths = invitee_paths[1:] + [
        "/scheduled_events/SUCCESSOR-4/invitees/TEST"
    ]
    resources = {}
    for index, (event_path, invitee_path) in enumerate(
        zip(checked_paths, invitee_paths)
    ):
        status = "canceled" if rescheduled else "active"
        resources[event_path] = {
            "uri": base + event_path,
            "event_type": consultation.calendly_event_type_uri,
            "status": status,
            "start_time": (now + timedelta(hours=1 if rescheduled else -1)).isoformat(),
            "end_time": (now + timedelta(hours=2)).isoformat(),
        }
        resources[invitee_path] = {
            "uri": base + invitee_path,
            "event": base + event_path,
            "status": status,
            "rescheduled": rescheduled,
            "new_invitee": base + successor_paths[index] if rescheduled else None,
            "old_invitee": base + invitee_paths[index - 1] if index else None,
        }

    get_resource = Mock(side_effect=resources.__getitem__)
    cancel = Mock()
    monkeypatch.setattr(cancellation_service, "get_resource", get_resource)
    monkeypatch.setattr(cancellation_service, "api_request", cancel)

    def check_result(db, sale_id, entitlement_id):
        result = cancellation_service.check_consultation_cancellation_result(
            db, sale_id, entitlement_id
        )
        assert result is expected_result
        return result

    monkeypatch.setattr(routes, "check_consultation_cancellation_result", check_result)
    _, post_url, fields = disposition_form(auth_client, consultation)
    response = auth_client.post(post_url, data=fields, follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == f"{sale_url}?disposition_result={outcome}"
    detail = auth_client.get(response.headers["location"])
    assert detail.status_code == 200
    assert message in detail.text
    assert "Retry at or after (UTC)" in detail.text
    assert [call.args[0] for call in get_resource.call_args_list] == list(resources)
    cancel.assert_not_called()

    row = consultation.cancellation
    db_session.refresh(row)
    assert row.provider_outcome == outcome
    assert row.verified_at is None
    assert row.next_attempt_at is not None
    assert row.next_attempt_at.replace(tzinfo=UTC) >= now + timedelta(minutes=1)
    assert row.event_uri == base + checked_paths[-1]
    assert row.invitee_uri == base + invitee_paths[-1]


@pytest.mark.parametrize("scope", ["sale", "entitlement"])
def test_admin_disposition_csrf_is_bound_to_sale_and_entitlement(
    auth_client, consultation, monkeypatch, scope
):
    _, _, fields = disposition_form(auth_client, consultation)
    service = Mock()
    monkeypatch.setattr(routes, "check_consultation_cancellation_result", service)
    sale_id, entitlement_id = consultation.sale_item.sale_id, consultation.id
    if scope == "sale":
        sale_id += 1
    else:
        entitlement_id += 1
    path = f"/admin/sales/{sale_id}/consultations/{entitlement_id}/disposition"
    cookie_name = f"consultation_disposition_csrf_{fields['csrf_id']}"
    auth_client.cookies.set(cookie_name, auth_client.cookies[cookie_name], path=path)

    response = auth_client.post(path, data=fields)

    assert response.status_code == 403
    service.assert_not_called()


def test_admin_disposition_requires_admin_with_valid_csrf(
    auth_client, consultation, monkeypatch
):
    _, post_url, fields = disposition_form(auth_client, consultation)
    auth_client.cookies.delete(ADMIN_COOKIE_NAME)
    service = Mock()
    monkeypatch.setattr(routes, "check_consultation_cancellation_result", service)

    response = auth_client.post(post_url, data=fields, follow_redirects=False)

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access denied"
    service.assert_not_called()


@pytest.mark.parametrize(
    "case", ["missing_fields", "missing_cookie", "wrong_token", "no_secret"]
)
def test_admin_disposition_rejects_invalid_csrf_before_service(
    auth_client, consultation, monkeypatch, case
):
    _, post_url, fields = disposition_form(auth_client, consultation)
    service = Mock()
    monkeypatch.setattr(routes, "check_consultation_cancellation_result", service)
    if case == "missing_fields":
        fields = {}
    elif case == "missing_cookie":
        auth_client.cookies.delete(f"consultation_disposition_csrf_{fields['csrf_id']}")
    elif case == "wrong_token":
        fields["csrf_token"] = "0" * 64
    else:
        monkeypatch.setattr(settings, "SECRET_KEY", " ")
        page = auth_client.get(f"/admin/sales/{consultation.sale_item.sale_id}")
        assert (
            "The consultation disposition check requires a configured secret key."
            in page.text
        )
        assert f'action="{post_url}"' not in page.text

    response = auth_client.post(post_url, data=fields, follow_redirects=False)

    assert response.status_code == 403
    service.assert_not_called()


def test_admin_disposition_form_has_csrf_fields_and_scoped_cookie(
    auth_client, consultation
):
    page, post_url, fields = disposition_form(auth_client, consultation)
    form = page.text.split(f'action="{post_url}"', 1)[1].split("</form>", 1)[0]
    assert f'name="csrf_id" value="{fields["csrf_id"]}"' in form
    assert f'name="csrf_token" value="{fields["csrf_token"]}"' in form
    cookie = next(
        value
        for value in page.headers.get_list("set-cookie")
        if value.startswith(f"consultation_disposition_csrf_{fields['csrf_id']}=")
    )
    assert f"Path={post_url}" in cookie
    assert "HttpOnly" in cookie
    assert "SameSite=strict" in cookie
    assert "Max-Age=900" in cookie
    assert page.headers["cache-control"] == "no-store"


def test_admin_disposition_cookie_is_secure_over_https(auth_client, consultation):
    page = auth_client.get(
        f"https://testserver/admin/sales/{consultation.sale_item.sale_id}"
    )
    assert page.status_code == 200
    cookie = next(
        value
        for value in page.headers.get_list("set-cookie")
        if value.startswith("consultation_disposition_csrf_")
    )
    assert "Secure" in cookie


def test_admin_disposition_reports_when_check_records_no_result(
    auth_client, db_session, consultation, monkeypatch
):
    consultation.cancellation.next_attempt_at = datetime.now(UTC) + timedelta(minutes=5)
    db_session.commit()
    _, post_url, fields = disposition_form(auth_client, consultation)
    verify = Mock()
    monkeypatch.setattr(cancellation_service, "_verify_meeting", verify)

    response = auth_client.post(post_url, data=fields, follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"].endswith("?disposition_result=not_recorded")
    detail = auth_client.get(response.headers["location"])
    assert "This check recorded no result." in detail.text
    assert "Retry at or after (UTC)" in detail.text
    verify.assert_not_called()


def test_admin_disposition_reports_persistence_failure(
    auth_client, consultation, monkeypatch
):
    _, post_url, fields = disposition_form(auth_client, consultation)
    service = Mock(side_effect=SQLAlchemyError("private database error"))
    monkeypatch.setattr(routes, "check_consultation_cancellation_result", service)

    response = auth_client.post(post_url, data=fields, follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"].endswith(
        "?disposition_result=persistence_error"
    )
    detail = auth_client.get(response.headers["location"])
    assert "The check encountered a save error." in detail.text
    assert "private database error" not in detail.text
    assert "Refund result" not in detail.text
    service.assert_called_once()


def test_admin_disposition_shows_booking_history_and_separate_refund_statuses(
    auth_client, db_session, consultation
):
    sale = consultation.sale_item.sale
    refund_request = RefundRequest(
        sale_id=sale.id,
        submission_token="f" * 64,
        purchase_reference=sale.sale_reference,
        customer_email=sale.customer_email,
        submitted_at=datetime.now(UTC),
        language="en",
        composition="service_only",
        status="pending",
    )
    db_session.add(refund_request)
    db_session.flush()
    consultation.cancellation.refund_request_id = refund_request.id
    consultation.cancellation.provider_outcome = "cancelled"
    consultation.cancellation.verified_at = datetime.now(UTC)
    db_session.commit()

    page = auth_client.get(f"/admin/sales/{sale.id}")

    assert page.status_code == 200
    assert "<dt>Booking history / entitlement state</dt><dd>booked</dd>" in page.text
    assert "Booked records that a booking was created." in page.text
    assert "<dd>Closed</dd>" in page.text
    assert "Access closed at (UTC)" in page.text
    assert "Calendly meeting disposition" in page.text
    assert 'class="sales-status sales-status--success">Cancelled</span>' in page.text
    assert 'class="sales-status sales-status--success">Verified</span>' in page.text
    assert "Verified at (UTC)" in page.text
    assert f"Refund request #{refund_request.id}" in page.text
    assert (
        'class="sales-status sales-status--pending">Response to customer required</span>'
        in page.text
    )
    assert 'class="sales-status sales-status--neutral">None started</span>' in page.text
    assert "Verify meeting and cancel if still upcoming" not in page.text
