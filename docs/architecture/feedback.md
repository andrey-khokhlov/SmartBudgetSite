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
- Admin may handle it privately through the reply workflow or publish it as a
  product review when all publication requirements are satisfied.
- Email sending is blocked after publication.

#### `purchase_or_download_issue`

- Used for private support when a customer has a purchase or download problem.
- A valid contact email is required so support can follow up. The service checks
  it after resolving the download support reference, which can supply the
  purchase email.
- Customers using a different contact address should include their purchase
  email or an available purchase or support reference in the message.
- It does not require the product-feedback purchase-verification flow.
- Admin may review the message, prepare a reply draft, and send one email reply
  when an email address is available.
- It must never be published as a public review.
- It may include a generic `support_reference` passed from a customer-facing
  support link.

### Support references

`FeedbackMessage.support_reference` is nullable, structured support context. It
does not create ownership and has no foreign key to an entitlement or payment
record. This keeps the field compatible with download references and future
payment references such as `PAY-*` without coupling private feedback to one
provider or domain entity.

Each `DownloadEntitlement` owns a unique, randomly generated public reference in
the format `DL-XXXXXXXX`. The suffix uses uppercase unambiguous alphanumeric
characters. The reference is independent from the private download token and
does not expose database identifiers, sale identifiers, customer data, provider
identifiers, storage keys, or exception text.

Download pages may link to `/feedback` using only the exact private
feedback type, the stored public support reference, and language context. The
feedback GET route validates these values and resolves an existing `DL-*`
reference through a service and repository before rendering customer context.
The feedback POST route validates the structured reference again before
persistence. Invalid, unknown, or unsupported prefill references are ignored;
malformed submitted references are rejected.

Payment support-reference generation is not implemented. The generic feedback
field and prefill contract only preserve compatibility for that future work.

### Protected admin workflow

Feedback administration is available through protected admin routes.

The list page:

- shows feedback ID, creation time, type, email, subject, and resolution state;
- orders unresolved messages first and newest messages first within each group;
- paginates the result set.

The detail page allows the admin to:

- view the message;
- mark it resolved or open;
- save or edit the reply draft;
- send the one permitted email reply;
- publish or unpublish eligible product feedback.

This is a lightweight operational inbox. It is not a helpdesk, ticketing system,
CRM, live chat system, or customer-success platform.

### Reply draft and email

`admin_reply` is an internal draft. It is not sent automatically and remains
editable before sending.

Email sending is a one-time action and requires:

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

An explicit new `purchase_or_download_issue` submission enqueues one Telegram
and one SMTP obligation in `feedback_notifications`. The restrictive Feedback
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
- `site_issue` and `general_question` always remain private.
- `purchase_or_download_issue` always remains private.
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
message. The form preselects the private `purchase_or_download_issue` type and
shows the purchase email and support reference as readonly. On submission,
the service uses the stored Sale email for a resolved reference. Subject and
message remain editable, and the customer must explicitly choose Send. The
alternate-email link opens ordinary Feedback with a required, editable contact
email and no purchase prefill. Prefilled responses use private no-store and
no-referrer headers.

If the customer selects another message type, the reference is hidden and
disabled so it is excluded from submission. The purchase email clears and
becomes editable. Switching back restores the readonly reference and email.
After a successful submission, the browser clears all
prefilled values and returns the form to a clean ordinary state while retaining
the success confirmation.

The prefill DTO never contains download tokens, provider identifiers, signed
URLs, storage keys, raw exceptions, database or ownership identifiers, or
internal statuses. Payment support prefill remains unimplemented.

## Approved next-sprint: purchase and download support

This section records the owner-approved target for the next bounded sprint. It
does not describe current behavior. Until implementation is complete, the public
form continues to use `purchase_or_download_issue`, and the existing Admin detail
page continues to provide only the actions listed under
[Protected admin workflow](#protected-admin-workflow).

### Customer classification and routing

Replace the combined purchase/download choice with two independent customer-facing
categories:

- **Payment or purchase issue**: checkout cannot be completed, a payment is
  declined or appears unresolved, money appears to have been charged without a
  confirmed order, or purchase details look incorrect.
- **Product delivery or download issue**: the purchase email or download link
  did not arrive, the protected link is unavailable or expired, or the download
  fails or produces an unusable file.

Retain a clear **Not sure / need help** path for customers who cannot reliably
classify the problem. Its persisted type and routing must be defined during the
implementation without silently treating it as proof of a payment or download
failure.

The selected category is a customer-provided description, not authoritative
commerce state. Admin context and available actions must be derived from current
Sale, SaleItem, payment-provider, and DownloadEntitlement records.

Before retiring `purchase_or_download_issue`, inspect production Feedback records.
If none exist, removal of obsolete test records and retirement of the legacy
category may be considered. If records exist, decide whether to retain, manually
reclassify, or delete them based on their relevance and applicable retention
requirements. Do not automatically classify or destructively clean up records
without explicit owner approval. Do not build historical compatibility solely
on the assumption that legacy records must be retained.

Payment support-reference generation is not implemented today. The sprint must
decide whether payment cases need a new opaque `PAY-*` reference or can rely on
email-based candidate lookup and explicit Admin disambiguation. Never expose a
Lava.top invoice ID or another provider identifier as a customer-facing reference.

### Feedback Admin support workspace

Redesign the Feedback detail page as a focused operational workspace with clear,
visually separated sections:

1. **Customer and request**: contact details, category, creation time, subject,
   original message, support reference, and attachments.
2. **Purchase and payment context**: a safely matched Sale, payment status,
   product/service composition, amount and currency, provider, and provider
   payment reference where available.
3. **Download access context**: for product-delivery cases, the related product,
   SaleItem, entitlement state and expiry, attempt allowance, and relevant
   recovery history.
4. **Customer communication**: the existing reply draft and one-time email
   action, with the destination and delivery result visible.
5. **Resolution**: current open/resolved state and the existing resolution action.

For payment/purchase issues, the workspace should help the operator identify the
Sale, inspect authoritative payment state, and continue through the existing
Lava.top investigation/reconciliation procedures. It must not mark a payment as
paid based on the customer's description or an unverified screenshot. The
operator must be able to prepare and send the existing customer email reply.

For delivery/download issues, resolve the exact Sale from a valid `DL-*` support
reference when available. Without an exact reference, email search may present
candidate Sales for explicit operator disambiguation; email alone is not proof of
ownership. Show the payment and entitlement context before offering recovery.

When a Sale is independently verified as paid and satisfies the existing G13B/G13C
eligibility rules, expose the existing Purchase Access Recovery preparation and
separate recovery-email actions directly from the Feedback case. Reuse the
existing service and all its safeguards: product-only Sale with one product item
and no refund operation, independent provider-evidence verification, existing
entitlement token rotation, 24-hour access window, attempt reset, retained
support reference and recovery history, purchase-language email, and existing
Resend idempotency/reconciliation behavior. Do not implement a second token
issuer, recovery record, or email sender. Consultation-only and mixed Sales remain
under the documented manual consultation-support procedure.

If a paid Sale has no entitlement or inconsistent fulfillment, keep recovery
unavailable and direct the operator to the existing G13D incident and
reconciliation procedures. Do not create or mutate entitlements directly from
Feedback, mark a Sale paid without authoritative provider evidence, or create a
replacement invoice merely to resolve the support case.

The workspace must fail safely and explain the next operator action when no Sale
matches, multiple candidates remain ambiguous, payment is pending/failed/refunded,
the product or entitlement does not match, the Sale composition is unsupported,
or recovery/email delivery is blocked or uncertain. It must not expose download
tokens, signed URLs, storage keys, provider secrets, or raw provider errors.

Agree the customer-facing categories, routing rules, and page wireframe before
implementation. Keep this a small founder-operated support tool; do not expand it
into a CRM, threaded email client, live chat, or general-purpose helpdesk.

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
