# Feedback Architecture and Workflow

## Document role

This document is the authoritative source for feedback and review workflow,
publication rules, and founder-operated feedback administration.

Backend layer boundaries are documented in `docs/architecture/backend.md`.
Implementation status and current priorities are documented in
`docs/current_state.md`.

## Purpose

SmartBudgetSite uses feedback as a private communication channel that may, in a
limited and deliberate case, provide the source material for a public product
review. The workflow is designed for clear, sustainable operation by a solo
founder rather than as a general-purpose support platform.

## Scope

This document covers:

- feedback message types and lifecycle;
- admin list and detail workflows;
- reply-draft and one-time email rules;
- current publication rules;
- product/SKU-scoped reviews;
- the intentionally deferred separation of private feedback from curated public
  reviews, Q&A, and FAQ content.

It does not define the general backend layers, product or pricing models, or
unrelated admin functionality.

## Current implemented behavior

### Feedback message types

#### `site_issue`

- Used for private support.
- Contact email is optional.
- Admin may review the message, prepare a reply draft, and send one email reply
  when an email address is available.
- It must never be published as a public review.

#### `general_question`

- Used for private communication.
- Contact email is optional.
- Admin may review the message, prepare a reply draft, and send one email reply
  when an email address is available.
- It must never be published as a public review.

#### `product_feedback`

- Used for product-related feedback.
- Requires the purchase email and a verified paid product purchase.
- Admin may save a draft and explicitly publish the feedback as a review when
  publication requirements are satisfied. Ordinary reply sending is restricted
  to the other Feedback types.

#### Purchase support

- `purchase_issue` covers checkout, payment, and order confirmation issues.
- `download_issue` covers product email, delivery, and download issues.
- `purchase_support` covers purchase-related issues the customer cannot classify.

All three topics are private, require a valid contact email, and enqueue urgent
operator alerts. They accept submissions without a verified paid purchase and
preserve the customer's selected topic. The selection describes the request.
Payment status, purchase ownership, and recovery eligibility require
authoritative commerce evidence. Admin may review the message, draft a reply,
and send one email under the existing reply rules.

Workstream A retired the former combined category without historical
compatibility or reclassification. The [deployment
procedure](../operations.md#feedback-classification-pre-deployment-check) owns
the production record check before rollout.

### Support references

`FeedbackMessage.support_reference` is nullable structured support context
(`VARCHAR(64)`). It has no foreign key to an entitlement or Sale.

Ordinary purchase support accepts an optional, editable **Purchase reference**
from the confirmation email. The feedback service trims surrounding whitespace
and validates the existing `Sale.sale_reference` format (`PAY-` followed by
14 characters from the canonical alphabet). It stores a valid value even if
there is no matching Sale. The manual path performs no purchase lookup and uses
the submitted contact email. The manual control uses the `purchase_reference`
multipart field. Product review submissions use that multipart field for the
separate verified `FP-*` reference.

Each `DownloadEntitlement` owns a unique, randomly generated public reference in
the format `DL-XXXXXXXX`. The suffix uses uppercase unambiguous alphanumeric
characters. The reference is independent from the private download token and
does not expose database identifiers, sale identifiers, customer data, provider
identifiers, storage keys, or exception text.

Download pages link to `/feedback` with `download_issue`, the stored public
support reference, and language context. Only this prefill flow uses the
`support_reference` multipart field. GET resolves existing `DL-*` references
before rendering purchase context. Invalid, unknown, or unsupported URL
references yield ordinary Feedback without purchase context. POST validates the
`DL-*` format again and uses the Sale email for a resolved reference. An
unresolved, well-formed submitted `DL-*` reference still requires a valid
submitted contact email. A submission carries at most one structured reference.
Malformed submitted values are rejected. The ordinary form explains how to
correct or clear an invalid purchase reference and still submit the request.

### Protected admin workflow

Feedback administration is available through protected admin routes.

The Overview shows global Open, Resolved and Total counts. It defaults to
Open requests, newest first, and supports status and category filters and search
by Feedback ID, contact email, subject or stored reference. Results are
paginated. Each row shows the ordinary reply sending state and links to one
detail workspace. Returning from the detail keeps the Overview filters,
search and page.

The detail shows the original customer and request, protected attachment
downloads, customer communication and manual resolution. The three purchase
support categories also show [Purchase & Payment and Download
Access](#purchase-and-download-support-workspace). Eligible product feedback
continues to use the explicit publish/unpublish action.

### Reply draft and email

`admin_reply` is an internal draft. It is not sent automatically and remains
editable before sending.

Email sending is a one-time action and requires:

- a private email-reply topic (site issue, general question or purchase support);
- a non-empty `admin_reply`;
- a non-empty customer email address;
- no previous send recorded in `reply_sent_at`;
- feedback that is not currently published.

After sending:

- `reply_sent_at` is set;
- `reply_sent_to_email` stores the destination address;
- any further conversation continues in the regular email client.

The admin interface is not a threaded email client. It sends the initial reply
only and does not manage an ongoing conversation thread.

### Publication and product reviews

The current direct-publication model uses fields on `feedback_messages`.
Eligibility is governed by the authoritative business rules below.

When published:

- `is_published = true`;
- `published_at` is set;
- email sending is blocked.

When unpublished:

- `is_published = false`;
- `published_at = null`.

Public display uses:

- `/reviews/{slug}` for one product;
- `/reviews` as a redirect to the configured default product review page.

Both URLs lead to the localized public HTML experience rather than an API-style
representation. The product page renders one semantic review article per
published item and a complete HTTP 200 empty state when none are available.
The existing public layout supplies the site header, footer, document language,
and language switching without a JavaScript dependency.

The review application boundary projects eligible feedback into public-only
display values: subject, message, optional author name, optional admin reply,
and publication timestamp. Templates do not receive customer email, purchase
or support references, internal identifiers, moderation state, administrative
metadata, page context, or user-agent data.

### Product-feedback purchase lookup

The implemented SEC-003, CODE-002, and CODE-001 flow preserves the low-friction
interaction while identifying the exact reviewed SKU:

1. The customer selects product feedback and enters the purchase email.
2. The browser performs the existing public purchase lookup roundtrip.
3. If one qualifying paid product purchase exists, the browser selects it
   automatically without displaying a selector.
4. If multiple qualifying paid product purchases exist, the browser displays a
   product selector.
5. The customer reviews, edits, and submits the feedback normally.

Email is a practical purchase lookup key for this flow. It is not strong proof
of identity, mailbox ownership, or exclusive authority to act for the purchase.
MVP does not add email confirmation, a magic link, a one-time code, or another
browser verification roundtrip.

When no qualifying purchase exists, the public response remains exactly
`{"verified": false}`. Verified responses contain a safe purchase list with only
an opaque `purchase_reference`, public product name, and public edition. They do
not return purchase dates, internal `sale_id`, `sale_item_id`, or `product_id`
values, provider identifiers, payment metadata, or other purchase details.

Product-feedback submission sends the email and `purchase_reference`, not an
internal ownership identifier. The public contract does not accept `sale_id`,
`sale_item_id`, or `product_id`. A successful browser lookup is UI state, not
authorization. The server normalizes the submitted email, resolves the opaque
reference only among paid product `SaleItem` rows owned by that email, rejects
forged and cross-email references, and persists the internally resolved
`product_id`.

The browser opens the protected feedback fields only when the response contains
the literal boolean result `verified === true` and at least one structurally
valid safe purchase. Multiple purchases require a selection before submission.
False, malformed, and request-error responses fail closed.

The lookup boundary applies 12 requests per 10 minutes per client IP before
request processing and 10 requests per 60 minutes per keyed HMAC of a validated,
normalized email before the service query. All positive and negative outcomes
consume quota. HTTP 429 uses the stable JSON error contract and `Retry-After`;
the browser keeps product feedback closed and announces the localized failure.

The accepted residual risk is that someone who knows a purchaser's email may
submit feedback as that purchaser. This does not expose a downloadable product,
payment information, or an internal purchase record; cannot modify a purchase;
and is mitigated operationally through feedback moderation.

CODE-002 establishes exact reviewed-product ownership through the opaque
reference validation, and CODE-001 persists the resolved product association on
the feedback record.

### Submission application boundary and atomicity

The feedback HTTP route owns multipart/form translation, browser empty-file
sentinel normalization, user-agent extraction, and response serialization. It
delegates the complete application workflow to the feedback service.

The feedback submission service owns attachment validation, purchase-ownership
resolution, support-reference validation, feedback and attachment persistence,
local file writes, and final transaction completion. Feedback repository
operations add and flush rows but do not commit.

A successful service call commits the feedback record, every accepted attachment
row, and any required urgent alert rows after all accepted local files are
written. If validation, a file write, database persistence, or the final commit
fails, the service rolls back the database session and removes every local file
written during that submission. A cleanup failure is logged using only the
generated stored filename and does not replace the original submission error.

The multipart submission boundary applies 5 requests per 15 minutes and 20 per
24 hours per client IP before body parsing. This ensures a denied request does
not enter the feedback service, create a database session or row, create a
directory, copy an attachment, or begin transaction work. The browser does not
automatically retry HTTP 429, retains selected attachments, treats
`Retry-After` as authoritative, and uses the existing localized assertive live
region for the failure.

### Urgent operator alerts

An explicit new `purchase_issue`, `download_issue`, or `purchase_support`
submission enqueues one Telegram and one SMTP obligation in
`feedback_notifications`. The restrictive Feedback
foreign key preserves the owning record and the unique Feedback/channel pair
preserves delivery state if insertion is repeated. Earlier submissions and
other Feedback types do not create alert obligations.

The existing Alert Dispatcher claims due rows, attempts Telegram first when both
channels are due, and falls back to due SMTP when Telegram acceptance is
unconfirmed. Provider acceptance records delivery and skips the other channel.
The outbox records attempts, lease and retry times, delivery time, and sanitized
outcomes. Ambiguous acceptance can result in duplicate delivery after retry or
fallback. Submission performs no alert network calls, and delivery failures
leave committed Feedback and attachments intact.

The payload contains only the Feedback ID, event type, and an instruction to
review Feedback in Admin. See the [Alert Dispatcher
procedure](../operations.md#g13d-3-operational-monitoring-target).

### Attachment lifecycle

Feedback attachments remain in private local application/VPS storage; they are
not stored in R2. Files live under `UPLOAD_DIR/feedback`, while
`FeedbackAttachment.storage_key` contains only a validated relative key in the
form `feedback/<random-name>.<extension>`. Absolute paths, traversal keys,
unexpected nesting, and paths that resolve outside the feedback root fail
closed.

Every attachment belongs to exactly one `FeedbackMessage` through its non-null
cascading foreign key. Resolution changes, publication, reply drafting, and
reply sending do not remove attachments. Attachments are retained for the same
lifetime as their owning feedback record. There is no automatic expiry or
background retention job.

One submission may contain at most five attachments, each no larger than 20 MiB,
with a combined attachment limit of 25 MiB. Per-file and aggregate sizes are
calculated from the existing upload streams without buffering complete files
solely for capacity validation. All limits are checked before the feedback row
or first attachment file is created.

Attachment downloads are available only through the protected admin route
`GET /admin/feedback/{feedback_id}/attachments/{attachment_id}`. The service
verifies row ownership, validates and resolves the persisted key, and requires
the physical file to exist. The response uses a sanitized original filename,
sets `X-Content-Type-Options: nosniff`, and never exposes the storage key or
physical path. There is no public or customer attachment endpoint.

Founder-operated reconciliation is read-only by default and reports missing
files, orphan files, and unsafe persisted keys. The explicit
`--delete-orphans` mode may remove only validated generated orphan files below
the feedback root. It never deletes database rows or files outside that root.

## Authoritative business rules

- Raw feedback is private by default and must not be displayed publicly as-is.
- Only `product_feedback` may currently be published.
- Publication requires both `admin_reply` and `product_id`.
- Public reviews belong to the exact product/SKU identified by `product_id`.
  Reviews are not global or shared across variants such as SmartBudget RU and
  SmartBudget INT.
- Public feedback lookup and submission contracts must not expose or accept
  internal purchase identifiers as browser authority. Exact product ownership
  resolution and persisted product association remain backend-owned
  responsibilities.
- `site_issue`, `general_question`, `purchase_issue`, `download_issue`, and
  `purchase_support` always remain private.
- Support references must never contain access tokens, provider identifiers,
  signed URLs, storage keys, raw exceptions, customer email addresses, or
  database identifiers.
- Publishing is an explicit admin action, not an automatic consequence of
  receiving positive feedback.
- Feedback, reviews, and Q&A are different content concepts:
  - feedback is raw private input;
  - a review is public content derived from approved product feedback;
  - Q&A is curated and rewritten public content.
- The admin workflow supports one initial email reply and does not become a
  threaded email client.

## Recorded test coverage

Existing documentation records service coverage for:

- email sending with a missing email, successful send, repeated-send rejection,
  missing reply, and published-feedback restriction;
- publication type validation, successful publication, publish/unpublish toggle,
  and missing-reply rejection;
- resolved-state toggling;
- reply-draft saving;
- empty-value normalization.

Route coverage is recorded for successful and repeated email sending and for
publish/unpublish behavior. SMTP is blocked in tests and mail is mocked globally.

The established testing boundary is:

- service tests cover business rules;
- route tests cover HTTP wiring.

### Browser and multipart validation

Feedback browser behavior must be tested as the browser sends it, not only as an
equivalent logical API payload. In particular, omitting the optional `files`
field from a test request does not reproduce `FormData` behavior when a browser
includes an empty multipart file part for an unselected file input.

Regression coverage for optional attachments must include:

- submission with no attachment selected through the real browser form;
- the browser-equivalent zero-byte empty-file sentinel;
- one or more valid named attachments;
- rejection of malformed upload states rather than treating them as absent.
- transaction rollback and local-file compensation when attachment persistence
  or the final commit fails, including failure after an earlier file write.
- the five-file, 20 MiB per-file, and 25 MiB aggregate limits;
- relative-key validation and protected administrative download behavior;
- read-only reconciliation and explicitly requested validated-orphan deletion.

Browser coverage for the dynamic form should also capture page and console
errors, verify initialization, switch through every supported message type, and
assert the expected visible and hidden fields. The general browser-validation
and release rules are defined in `../operations.md`.

### Accessible dynamic form state

The Feedback form uses three non-competing status regions: one for submission,
one for purchase verification, and one for attachment selection. Progress and
successful completion use polite atomic status semantics. Submission,
purchase-verification, and attachment errors change their owning region to an
assertive alert so the same visible message is also announced promptly.
Replacing the status-region text for every transition keeps repeated attempts
announceable without duplicating messages in a second region.

The purchase status is associated with the email control while verification is
active or has produced a result, and with the purchase selector when multiple
qualifying purchases make that selector visible and required. A no-purchase
result marks the email invalid. Transport or validation failure remains
associated with the email without claiming that a syntactically valid address
is invalid. Editing the email, changing message type, or completing a successful
check clears obsolete invalid and error state.

Subject, message, attachment, support-reference, and purchase-selection controls
are disabled and are not required while their groups are hidden. Hiding a group
also clears stale invalid state. When subject and message become visible they
return to native required validation; invalid events expose `aria-invalid`, and
valid input clears it. Attachment changes use their dedicated status for no
selection, safe filename summaries, and localized invalid-type errors without
displaying client paths.

Purchase confirmation does not move focus for a single automatically selected
purchase. An Enter-triggered check with multiple purchases moves focus once to
the newly displayed required selector; verification caused by ordinary blur
does not steal focus.

## Download support-flow prefill

The download-to-Feedback flow minimizes repeated typing
without submitting anything automatically. After an existing `DL-*` reference
is resolved server-side, a small service-level DTO carries only customer-facing
context: customer email, public support reference, public product name and
edition, release version, purchase date, and localized initial subject and
message. The form preselects the private `download_issue` type and
shows the purchase email and support reference as readonly. On submission,
the service uses the stored Sale email for a resolved reference. Subject and
message remain editable, and the customer must explicitly choose Send. The
alternate-email link opens ordinary `download_issue` Feedback with a required,
editable contact email and optional purchase reference. Prefilled responses use
private no-store and no-referrer headers.

If the customer selects another message type, the reference is hidden and
disabled so it is excluded from submission. The purchase email clears and
becomes editable. Prefilled subject and message drafts are held apart from the
ordinary draft while the customer uses another topic. Switching back restores
the readonly reference, email and download draft. Changing topics clears the
editable purchase reference. After successful submission, the browser clears all
prefilled values and returns the form to a clean ordinary state while retaining
the success confirmation.

The prefill DTO never contains download tokens, provider identifiers, signed
URLs, storage keys, raw exceptions, database or ownership identifiers, or
internal statuses.

## Purchase and download support workspace

The protected detail workspace has five sections for purchase cases: Customer &
Request, Purchase & Payment, Download Access, Customer Communication, and
Resolution.

Purchase identification uses the stored `PAY-*` Sale reference or `DL-*`
entitlement reference. A download reference must connect to a product SaleItem
and its purchased release before it identifies a Sale. Unknown, malformed or
inconsistent references allow lookup by exact purchase email across all
payment states. The contact email provides the initial search value. Every
email match requires explicit confirmation, including a single candidate.
The server validates the candidate against the searched email on confirmation.
The confirmed selection stays in a signed case-scoped cookie for 30 minutes.
It is tied to the current purchase identity and requires no durable
Feedback-to-Sale relationship. A match supplies diagnostic context.
The contact and purchase emails are shown separately and a difference is flagged.

The workspace derives local payment and refund guidance from the Sale and
refund operation, and shows the Sale composition and link to Sale Detail.
It distinguishes local paid status from independent provider verification.
Download Access uses the existing entitlement checker for current access and
attempt limits. Missing or inconsistent fulfillment points to G13D. An attempt
records access-link issuance and does not establish a completed download.
Consultation-only and mixed Sales follow manual consultation support.

The workspace exposes the existing [G13B/G13C
operations](commerce_and_delivery.md#admin-purchase-access-recovery-g13bg13c)
for eligible Sales. Each protected mutation validates its form, reloads the
purchase target under the Sale lock and reuses the service eligibility
checks. Preparation requires independent provider evidence, a reason and
acknowledgment that the previous token will be invalidated. It rotates the
existing entitlement for 24 hours, resets attempts and retains the support
reference. Sending is a separate action in the purchase language to the Sale
purchase email. Email correction is available through the existing Sale Detail
operation. The workspace shows the latest recovery and up to five recent
records, with their preparation time, recipient, delivery state and attempt
history. Provider acceptance and mailbox delivery have separate meanings.
Failed or uncertain delivery follows the existing recovery and reconciliation
rules without another token rotation.

The ordinary reply remains a separate one-time message to the Feedback contact
email. Resolution and reopening are manual. They update only the Feedback
record and can be performed without an ordinary reply. The workspace does not
render generated download tokens, signed URLs, storage keys, provider secrets
or raw provider errors.

## Post-MVP product enhancement

Add a **Leave feedback** entry point directly inside the SmartBudget workbook so
legitimate users can open the feedback form from the product itself without
manually entering their purchase email. This is a future product enhancement,
not part of the SEC-003 MVP security boundary and not currently implemented
behavior.

## Intentionally deferred target architecture

The current use of `feedback_messages.is_published` is transitional. It remains
the implemented behavior until a separate public-content model is explicitly
introduced.

The target separation is:

- `feedback_messages` — private raw input that is never itself a public display
  entity;
- `product_reviews` — explicitly approved and curated public reviews linked to
  `product_id`;
- `product_qna` — curated product questions and founder answers;
- curated FAQ content — generally useful questions and answers with optional
  product association, visibility, and ordering metadata.

Separate entities allow private support, reviews, Q&A, and FAQ content to have
independent lifecycles. Public records may retain the relevant product reference,
curated text and reply, publication state, timestamps, and an optional display
name or anonymized author label.

This target is intentionally deferred. It must not be described as current
behavior, and implementation should occur only when that work is explicitly in
scope.
