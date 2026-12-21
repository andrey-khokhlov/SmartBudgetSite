# Release Readiness

## 1. Purpose

This document defines the criteria for declaring SmartBudgetSite ready for its
first public commercial release. It is the authoritative release-governance
source for the required architectural properties, the official remediation
backlog, the expected release gaps, and the final completion boundary.

This document does not replace the domain rules under `docs/architecture/`, the
implementation snapshot in `current_state.md`, or the operational procedures in
`operations.md`. `release_uiux_requirements.md` owns the detailed approved
public release experience (R01–R55); approval does not close implementation or
validation gates. Supporting audit/research artifacts do not authorize
implementation by themselves.

## 2. Release Philosophy

SmartBudgetSite is product infrastructure for SmartBudget. It supports product
presentation, commerce, delivery, consultation access, and customer support, but
it is not the primary financial-planning product. SmartBudget Excel remains the
primary product platform and preserves the local-first, forecasting-first
experience defined in `product_positioning.md`.

After the first public release, SmartBudgetSite should move predominantly into a
maintenance and targeted-improvement mode so that the main development focus can
return to SmartBudget Excel. The site must therefore enter release with stable
security boundaries, explicit transaction ownership, reliable product delivery,
and sustainable operational behavior. The quality threshold is higher than for
an MVP that is expected to undergo continuous architectural redevelopment after
launch.

Release preparation should strengthen the existing architecture rather than
replace it. Broad rewrites, speculative abstractions, and enterprise features
are not release-readiness requirements.

## 3. Release Readiness Criteria

### Security

- Public, customer, and administrative boundaries are explicit and fail closed.
- Private feedback, purchase data, credentials, and capability URLs are exposed
  only within their intended access context.
- Production secrets and administrative session transport are validated and
  protected.
- Public entry points have coherent replay, abuse, logging, and cache-safety
  boundaries.

### Persistence

- Each multi-step workflow has one explicit transaction owner.
- Failed workflows do not leave unintended partial database state.
- SQLAlchemy models, Alembic history, and the PostgreSQL schema express the same
  domain invariants.
- Entitlements originate only from valid paid ownership and remain tied to the
  correct purchased item.

### Release workflow

- Release upload has defined resource, conflict, failure, and recovery
  boundaries.
- Database state and external object-storage side effects cannot silently
  diverge or overwrite an existing release.
- Publication is an explicit domain action that preserves the one-active-release
  invariant and is available through the administrative workflow.

### Operations

- Critical webhook, storage, payment, delivery, and support outcomes are
  observable without exposing secrets or customer capability URLs.
- Backup and recovery procedures are implementable and validated in the release
  environment.
- Supported customer journeys can be diagnosed and completed operationally from
  their public entry point through the required administrative follow-up.

### Documentation

- Active documentation describes actual persistent behavior and approved domain
  rules.
- Configuration values have explicit ownership, environment scope, and
  precedence.
- Volatile implementation observations are not presented as permanent
  architectural properties.

### Accessibility

- Public pages declare the correct language.
- Essential form state, validation errors, and completion messages are available
  to assistive technologies.

### Deployment

- The public environment uses an approved production startup path, PostgreSQL
  migrations, HTTPS, trusted-host policy, private object storage, and secure
  server-owned configuration.
- External integrations are validated using real provider behavior in the
  release environment before the product is made public.

## 4. Official Release Backlog

This section is the authoritative remediation tracker for the accepted
release-critical findings. Each identifier has exactly one authoritative
description below. Audit, verification, and planning reports provide historical
context but do not override the accepted end states recorded here.

### Status model and task selection

Use only these statuses:

- `Not started` — no implementation with the required regression validation has
  been confirmed;
- `In progress` — implementation work has started but the accepted end state has
  not been fully validated;
- `Completed` — the accepted end state, required regression tests, and applicable
  documentation updates have all been confirmed;
- `Blocked` — work cannot proceed until a recorded dependency or approved
  external decision is resolved.

Items are ordered by the accepted remediation sequence. The next implementation
task is the first row whose status is not `Completed`. When related consecutive
items are marked as one task below, they should be delivered and validated
together even though each finding retains its own identifier.

**Official Release Backlog status: all items completed.**

| Order | Group | Identifier | Short title | Status |
|---:|---|---|---|---|
| 1 | Security configuration | `SEC-004` | Fail-closed production secrets | `Completed` |
| 2 | Security configuration | `SEC-006` | Secure production admin cookie | `Completed` |
| 3 | Feedback security | `SEC-001` | Protect private feedback listing | `Completed` |
| 4 | Feedback security | `SEC-002` | Protect feedback status mutation | `Completed` |
| 5 | Webhook operations | `OPS-002` | Preserve structured webhook audit fields | `Completed` |
| 6 | Calendly security | `SEC-005` | Enforce webhook timestamp tolerance | `Completed` |
| 7 | Release upload | `REL-003` | Bound release-upload resource use | `Completed` |
| 8 | Accessibility | `A11Y-001` | Declare the active document language | `Completed` |
| 9 | Database | `DB-001` | Restore model and migration parity | `Completed` |
| 10 | Consultations | `CODE-003` | Require paid consultation ownership | `Completed` |
| 11 | Calendly persistence | `CONS-001` | Persist webhook lifecycle transitions | `Completed` |
| 12 | Public purchase API | `SEC-003` | Limit public purchase lookup disclosure | `Completed` |
| 13 | Feedback integrity | `CODE-002` | Verify ownership of the reviewed product | `Completed` |
| 14 | Feedback integrity | `CODE-001` | Persist the verified product association | `Completed` |
| 15 | Feedback transactions | `ARCH-003` | Make feedback submission atomic | `Completed` |
| 16 | Feedback layering | `ARCH-001` | Establish a feedback application boundary | `Completed` |
| 17 | Feedback storage | `SEC-011` | Define the attachment lifecycle | `Completed` |
| 18 | Accessibility | `A11Y-002` | Expose dynamic form status accessibly | `Completed` |
| 19 | Download security | `SEC-009` | Protect capability URLs across boundaries | `Completed` |
| 20 | Abuse protection | `SEC-007` | Establish coherent rate limits | `Completed` |
| 21 | Release storage | `REL-004` | Reconcile R2 and database side effects | `Completed` |
| 22 | Release workflow | `REL-005` | Complete administrative publication | `Completed` |
| 23 | Documentation | `DOC-002` | Define the port configuration contract | `Completed` |
| 24 | Documentation | `DOC-003` | Align Calendly lifecycle claims | `Completed` |

### Authoritative item descriptions

#### 1. `SEC-004` — Fail-closed production secrets

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** Production settings accept empty `ADMIN_TOKEN` and `SECRET_KEY`,
  allowing the application to start without a valid administrative security
  boundary.
- **Accepted end state:** Production startup is impossible when required
  security secrets are absent or empty.
- **Dependencies:** None.
- **References:** [Backend configuration boundary](architecture/backend.md#configuration-boundary),
  [operations configuration rule](operations.md#configuration-completion-rule).

#### 2. `SEC-006` — Secure production admin cookie

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** The accepted MVP token/cookie administration model does not
  protect the admin cookie for production transport.
- **Accepted end state:** The MVP authentication model remains in place, while
  the admin cookie is protected in the production environment and remains usable
  in its intended development environment.
- **Dependencies:** `SEC-004`.
- **References:** [Consultation administration boundary](architecture/consultations.md#administration-and-operations),
  [deployment validation](operations.md#deployment-and-external-integration-validation).

#### 3. `SEC-001` — Protect private feedback listing

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** A public API endpoint can return recent private feedback,
  including customer and request metadata, without an administrative boundary.
- **Accepted end state:** No public endpoint exposes private feedback or its
  personally identifying data; operational feedback listing remains available
  only in the protected administrative context.
- **Dependencies:** None; delivered together with `SEC-002`.
- **References:** [Feedback protected admin workflow](architecture/feedback.md#protected-admin-workflow),
  [feedback authoritative rules](architecture/feedback.md#authoritative-business-rules).

#### 4. `SEC-002` — Protect feedback status mutation

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** A public API endpoint can change the resolved state of feedback
  without administrative authorization.
- **Accepted end state:** Feedback lifecycle mutations are available only within
  the protected administrative context.
- **Dependencies:** Delivered together with `SEC-001`.
- **References:** [Feedback protected admin workflow](architecture/feedback.md#protected-admin-workflow),
  [backend request flow](architecture/backend.md#request-flow).

#### 5. `OPS-002` — Preserve structured webhook audit fields

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** Webhook processing supplies provider, event, and status fields to
  logging, but the active output contract does not preserve those fields for
  operations.
- **Accepted end state:** Operational webhook records contain the provider,
  event, and processing status needed to diagnose supported, rejected, ignored,
  and mismatched deliveries.
- **Dependencies:** None.
- **References:** [Calendly webhook boundary](architecture/consultations.md#webhook-boundary),
  [Release Readiness Review](operations.md#release-readiness-review).

#### 6. `SEC-005` — Enforce webhook timestamp tolerance

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** A correctly signed Calendly payload remains acceptable regardless
  of the age of its signed timestamp.
- **Accepted end state:** Webhook authenticity includes an explicit, tested
  tolerance window, and correctly signed events outside that window are rejected
  safely.
- **Dependencies:** `OPS-002` should precede final validation so rejection is
  observable.
- **References:** [Calendly webhook boundary](architecture/consultations.md#webhook-boundary),
  [reconciliation and idempotency](architecture/consultations.md#reconciliation-and-idempotency).

#### 7. `REL-003` — Bound release-upload resource use

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** Administrative release upload can read an archive into process
  memory without an established size boundary.
- **Accepted end state:** Release upload has an enforced resource boundary and
  cannot consume unbounded application memory.
- **Dependencies:** None; must precede `REL-004`.
- **References:** [Release administration](architecture/commerce_and_delivery.md#release-administration),
  [file storage](architecture/commerce_and_delivery.md#file-storage).

#### 8. `A11Y-001` — Declare the active document language

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** The base document declares English even when the rendered page is
  Russian.
- **Accepted end state:** Every localized public page declares its actual active
  language consistently.
- **Dependencies:** None.
- **References:** [Operations validation policy](operations.md#validation-policy).

#### 9. `DB-001` — Restore model and migration parity

- **Source:** Confirmed Defect; architecture decision: Accepted with Design
  Change.
- **Finding:** SQLAlchemy metadata and the PostgreSQL migration result disagree
  on consultation timestamp types and the active product-price uniqueness index.
- **Accepted end state:** Models, Alembic history, and PostgreSQL agree on
  timezone semantics while preserving the approved one-active-price domain
  invariant; a clean PostgreSQL parity check confirms the result.
- **Dependencies:** None; must precede final consultation persistence work.
- **References:** [Backend database schema parity](architecture/backend.md#database-schema-parity),
  [commerce ownership rules](architecture/commerce_and_delivery.md#sales-and-sale-items).

#### 10. `CODE-003` — Require paid consultation ownership

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** Consultation entitlement creation does not enforce that the
  owning sale is paid.
- **Accepted end state:** A consultation entitlement can exist only for a valid
  paid consultation service item.
- **Completed behavior:** Consultation entitlement creation requires an owning
  sale whose payment status is `PaymentStatus.PAID`.
- **Regression validation:** Paid consultation creation succeeds, while pending,
  failed, refunded, missing-sale, product-item, non-consultation-service, and
  duplicate cases are covered by rejection tests.
- **Dependencies:** `DB-001`.
- **References:** [Consultation entitlement](architecture/consultations.md#consultation-entitlement),
  [commerce sales and sale items](architecture/commerce_and_delivery.md#sales-and-sale-items).

#### 11. `CONS-001` — Persist webhook lifecycle transitions

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** Calendly webhook processing mutates and flushes an entitlement,
  but the HTTP workflow does not complete the transaction, so the change is
  rolled back when the request session closes.
- **Accepted end state:** Successful supported Calendly webhook processing leaves
  the entitlement in the intended durable committed lifecycle state.
- **Completed behavior:** The Calendly webhook HTTP route owns the successful
  request transaction. It commits only after webhook processing succeeds and
  returns HTTP 204 only after the commit completes. Lower-level lifecycle
  services continue to flush without owning the commit.
- **Regression validation:** The focused webhook route suite passes 8 tests. Its
  durability regression sends a signed request through the actual HTTP endpoint
  and confirms the booked lifecycle state through a fresh independent SQLAlchemy
  session after the request session closes. The full suite passes 252 tests.
- **Dependencies:** `DB-001` and `CODE-003`; final validation also depends on
  `OPS-002` and `SEC-005`.
- **References:** [Backend transaction boundaries](architecture/backend.md#transaction-boundaries),
  [Calendly webhook boundary](architecture/consultations.md#webhook-boundary).

#### 12. `SEC-003` — Limit public purchase lookup disclosure

- **Source:** Confirmed Defect; architecture decision: Accepted with Design
  Change.
- **Finding:** Customer email alone can retrieve purchase existence and detailed
  sale context through the public API.
- **Accepted end state:** The public lookup treats the entered customer email as
  a practical purchase lookup key, not as strong identity or mailbox proof. Its
  SEC-003 baseline returns only whether a qualifying paid product purchase
  exists. The later paired `CODE-002` and `CODE-001` work may add only the safe
  product context required to select the reviewed SKU. Purchase dates, internal
  sale, sale-item, or product identifiers, provider identifiers, and payment
  metadata remain excluded. Product-feedback ownership verification remains
  server-side, and internal identifiers never become part of the public browser
  contract.
- **Accepted residual risk:** Someone who knows a purchaser's email may submit
  feedback as that purchaser. This MVP risk is accepted because the flow exposes
  no downloadable product, payment information, or internal purchase record;
  permits no purchase modification; and remains subject to feedback moderation.
  Email confirmation, magic links, one-time codes, and an additional browser
  verification roundtrip are not required for MVP.
- **Implemented boundary:** At SEC-003 completion,
  `POST /v1/check-purchase` returned only `{"verified": true}` or
  `{"verified": false}`. The paired `CODE-002` and `CODE-001` implementation
  subsequently extended verified responses with an opaque purchase reference
  and public product name and edition so the exact reviewed SKU can be selected.
  Zero-purchase responses remain unchanged. The browser receives and submits no
  internal purchase identifier, and the public product-feedback contract does
  not accept `sale_id` or `product_id`. False, malformed, and error responses
  fail closed.
- **Regression validation:** The focused API suites pass 26 tests, the Feedback
  browser suite passes 7 tests, and the full ordinary suite passes 253 tests.
  `git diff --check` also passes.
- **Dependencies:** The public feedback boundaries in `SEC-001` and `SEC-002`
  should be stable first.
- **References:** [Commerce public purchase lookup](architecture/commerce_and_delivery.md#public-purchase-lookup),
  [feedback product-purchase lookup](architecture/feedback.md#product-feedback-purchase-lookup).

#### 13. `CODE-002` — Verify ownership of the reviewed product

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** Product-feedback verification checks a paid sale and email but
  does not prove that the reviewed product is one of that sale's items.
- **Accepted end state:** Product feedback is accepted only when the exact
  reviewed product belongs to the verified paid purchase.
- **Completed behavior:** Paid product `SaleItem` rows for the normalized email
  are represented publicly by an opaque `purchase_reference` plus product name
  and edition. Submission resolves the reference only within paid product
  purchases owned by the supplied email, so forged, unpaid, missing, and
  cross-email references cannot select a product.
- **Regression validation:** Zero-, one-, and multiple-purchase lookup cases,
  forged-reference rejection, and wrong-email rejection are covered. The
  focused purchase-check and feedback API suites pass 29 tests, the Feedback
  browser suite passes 8 tests, and the full ordinary suite passes 256 tests.
- **Dependencies:** `SEC-003` establishes the public purchase-lookup boundary;
  delivered together with `CODE-001`.
- **References:** [Feedback authoritative rules](architecture/feedback.md#authoritative-business-rules),
  [SaleItem ownership](architecture/commerce_and_delivery.md#sales-and-sale-items).

#### 14. `CODE-001` — Persist the verified product association

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** Accepted product feedback does not persist the product association
  established by purchase verification, preventing reliable product-scoped
  publication.
- **Accepted end state:** Every accepted product feedback record retains its
  verified product association, consistent with any stored sale context.
- **Completed behavior:** After ownership validation, feedback creation receives
  only the internally resolved `product_id` and persists it on
  `FeedbackMessage`. The browser never receives or submits that identifier.
- **Regression validation:** The accepted product-feedback regression confirms
  that the exact resolved product ID is stored. The paired focused API suites
  pass 29 tests, the Feedback browser suite passes 8 tests, and the full
  ordinary suite passes 256 tests.
- **Dependencies:** Delivered together with and after the ownership rule in
  `CODE-002`.
- **References:** [Feedback publication and product reviews](architecture/feedback.md#publication-and-product-reviews),
  [feedback authoritative rules](architecture/feedback.md#authoritative-business-rules).

#### 15. `ARCH-003` — Make feedback submission atomic

- **Source:** Confirmed Defect; architecture decision: Accepted with Design
  Change.
- **Finding:** Feedback is committed before attachment persistence completes, so
  an attachment failure can return an error while leaving partial feedback state.
- **Accepted end state:** Feedback submission has one explicit transaction owner
  and completes with either the full accepted persistent result or no unintended
  partial state.
- **Completed behavior:** The feedback application service is the explicit
  transaction owner. Feedback and attachment repositories flush without
  committing. The service commits only after every accepted attachment file and
  database row is ready; failure rolls back the database session and removes
  every local file written by the submission.
- **Regression validation:** The focused feedback API and service suites pass 45
  tests, including validation, persistence, later-file, commit-failure,
  compensation, ownership, support-reference, and route-delegation cases. The
  Feedback browser suite passes 8 tests and the full ordinary suite passes 264
  tests.
- **Dependencies:** `CODE-001` and `CODE-002`; delivered together with
  `ARCH-001`.
- **References:** [Backend transaction boundaries](architecture/backend.md#transaction-boundaries),
  [feedback browser and multipart validation](architecture/feedback.md#browser-and-multipart-validation).

#### 16. `ARCH-001` — Establish a feedback application boundary

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** Feedback request handling owns validation, purchase decisions,
  filesystem work, persistence, and transaction behavior directly in the route.
- **Accepted end state:** The route owns only the HTTP boundary, while the
  existing service and repository layers own the feedback workflow according to
  their approved responsibilities.
- **Completed behavior:** The route translates the multipart HTTP request,
  normalizes the browser empty-file sentinel, and serializes the response. The
  application service owns business validation, ownership resolution, local
  file workflow, persistence orchestration, compensation, and transaction
  completion; repositories remain persistence-only.
- **Regression validation:** Route delegation is covered directly, and the
  focused feedback API and service suites pass 45 tests. The Feedback browser
  suite passes 8 tests and the full ordinary suite passes 264 tests.
- **Dependencies:** `CODE-001`, `CODE-002`, and `ARCH-003`; delivered together
  with `ARCH-003` after business behavior is stable.
- **References:** [Backend request flow](architecture/backend.md#request-flow),
  [backend feature pattern](architecture/backend.md#feature-implementation-pattern).

#### 17. `SEC-011` — Define the attachment lifecycle

- **Source:** Confirmed Defect; architecture decision: Accepted with Design
  Change.
- **Finding:** Per-file validation exists, but feedback attachments have no
  complete aggregate-capacity, cleanup, failure, retention, and operational
  access contract.
- **Accepted end state:** Attachments have explicit ownership, capacity,
  retention, failure, cleanup, and operational handling semantics consistent
  with an atomic feedback submission.
- **Completed behavior:** Attachments remain in private local storage under
  `UPLOAD_DIR/feedback` and persist validated relative keys only. They share the
  owning feedback lifetime, support admin-authenticated downloads, enforce five
  files, 20 MiB per file, and 25 MiB combined, and log cleanup failures without
  replacing the original error. Reconciliation is read-only by default; its
  explicit deletion flag removes only validated generated orphan files below
  the feedback root.
- **Existing-data and schema validation:** The active PostgreSQL database was at
  Alembic head `2f6a9d7c4e10` with zero attachment rows before implementation,
  and the site has not yet been publicly deployed. No legacy key conversion or
  schema migration was required. PostgreSQL `alembic check` reported no new
  upgrade operations.
- **Regression validation:** The focused attachment, service, API, admin-route,
  and reconciliation suites pass 71 tests, the Feedback browser suite passes 8
  tests, and the full ordinary suite passes 290 tests.
- **Dependencies:** `ARCH-003` and `ARCH-001`.
- **References:** [Feedback browser and multipart validation](architecture/feedback.md#browser-and-multipart-validation),
  [operations validation policy](operations.md#validation-policy).

#### 18. `A11Y-002` — Expose dynamic form status accessibly

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** Dynamic feedback errors and status changes are not reliably
  announced or associated with their controls for assistive technologies.
- **Accepted end state:** Essential validation errors, state changes, and
  completion messages are available through the semantic accessibility contract
  of the form.
- **Completed behavior:** Submission, purchase-verification, and attachment
  changes have separate localized atomic live regions. Progress and success use
  polite status semantics; failures use assertive alert semantics. Purchase
  outcomes are associated with the email and, when required, the
  multiple-purchase selector. Hidden controls are disabled and lose stale
  required or invalid state, while visible required controls continue to use
  native browser validation. A single verified purchase does not move focus;
  an Enter-triggered multiple-purchase check focuses the required selector once.
- **Regression validation:** The focused rendered Feedback contract and API
  suites pass 33 tests, including English and Russian markup. The Chromium
  Feedback suite passes 12 tests covering progress, success, repeated failure,
  purchase outcomes, error cleanup, required selection, hidden controls,
  attachment announcements, keyboard operation, focus, and successful reset.
  The full ordinary suite passes 292 tests.
- **Dependencies:** The feedback response and error behavior from `ARCH-003` and
  `ARCH-001` should be stable first.
- **References:** [Feedback browser validation](architecture/feedback.md#browser-and-multipart-validation),
  [operations validation policy](operations.md#validation-policy).

#### 19. `SEC-009` — Protect capability URLs across boundaries

- **Source:** Confirmed Defect; architecture decision: Accepted with Design
  Change.
- **Finding:** Download and booking capability URLs can cross access-log and
  cache boundaries without a complete protection policy.
- **Accepted end state:** Capability URLs are not retained in unsafe caches or
  operational logs and do not propagate beyond the request contexts that require
  them.
- **Completed behavior:** Download and consultation booking path families apply
  private no-store cache headers and `Referrer-Policy: no-referrer` to successful
  pages, handled errors, unsupported methods, POST responses, and signed-R2
  redirects. Uvicorn access logging remains enabled but removes query strings
  and redacts literal or percent-encoded capability paths. SQLAlchemy hides
  bound parameters globally. Signed R2 responses carry private no-store and
  expired-date overrides without changing their TTL or attachment disposition.
  The development consultation helper masks its output unless the sensitive
  full-capability flag is explicitly supplied.
- **Regression validation:** The focused capability, access-log, SQL,
  signed-R2, helper-script, and support-isolation suite passes 50 tests. The
  full ordinary suite passes 312 tests. Changed-file Ruff and Black checks pass.
  Browser behavior and the not-yet-created production reverse-proxy/CDN
  configuration were not claimed as validated; the release environment must
  confirm access-log suppression, cache bypass, and provider telemetry behavior.
- **Dependencies:** `SEC-003` should establish the related public data-access
  boundary first.
- **References:** [Commerce download entitlement](architecture/commerce_and_delivery.md#download-entitlement),
  [consultation booking token](architecture/consultations.md#booking-token-and-lifecycle).

#### 20. `SEC-007` — Establish coherent rate limits

- **Source:** Confirmed Defect; architecture decision: Accepted with Design
  Change.
- **Finding:** Public forms, purchase lookup, booking, downloads, and admin login
  have no coherent application-and-perimeter abuse policy.
- **Accepted end state:** Every abuse-sensitive entry point in scope has an
  explicit application limit and predictable failure behavior. Perimeter
  quotas for the approved route groups are tracked under
  [SEC-012](#public-deployment-perimeter-sec-012).
- **Completed behavior:** A project-owned, thread-safe process-local
  rolling-window limiter protects feedback before multipart parsing, purchase
  lookup by IP and normalized-email HMAC, public checkout initiation at 8
  attempts per 10 minutes per client IP before commerce or provider work,
  download and consultation route families by IP and capability HMAC, shared
  admin authentication failures, and Calendly before and after signature
  verification. Responses use deterministic HTTP 429, integer `Retry-After`,
  stable JSON or localized HTML, while capability responses retain SEC-009
  headers. Bounded state fails closed, rejection logging is coalesced and
  privacy-safe, and direct development disables proxy-header interpretation.
- **Production boundary:** Initial production requires application rate
  limiting and exactly one application worker. Restart counter reset is an
  accepted residual risk. Multi-worker production is prohibited until a shared
  atomic backend is approved. Validate trusted-proxy behavior and production
  application quota enforcement under SEC-012.
- **Regression validation:** The focused SEC-007 and affected-boundary suites
  pass 115 tests, the full ordinary suite passes 343 tests, and the Chromium
  Feedback suite passes 14 tests. Changed-file Ruff and Black checks and
  `git diff --check` pass.
- **Dependencies:** `SEC-001`, `SEC-002`, `SEC-003`, and `SEC-009` must establish
  the final protected endpoint contracts first.
- **References:** [Operations validation policy](operations.md#validation-policy),
  [Release Readiness Review](operations.md#release-readiness-review).

#### 21. `REL-004` — Reconcile R2 and database side effects

- **Source:** Confirmed Defect; architecture decision: Accepted with Design
  Change.
- **Finding:** Release upload performs an external storage side effect before the
  database workflow is guaranteed to succeed, allowing overwrite or orphaned
  object states.
- **Accepted end state:** Release upload has explicit conflict, retry, cleanup,
  and recovery semantics; a failed database operation cannot silently damage an
  existing object or leave an unowned object without a recoverable outcome.
- **Completed behavior:** Uploads use unique opaque managed keys, verify R2
  metadata before persistence, return an existing verified release for exact
  retries, reject material conflicts without storage changes, and classify
  concurrent constraint races. Compensation deletes only a proven-unowned
  attempt object after a fresh database ownership check; uncertainty or cleanup
  failure retains the object with an opaque operation reference.
- **Recovery:** The founder-operated reconciliation command reports missing,
  mismatched, unexpected, and orphaned objects without mutation by default.
  Explicit deletion is restricted to sufficiently old current-format orphan
  keys and repeats the database ownership check immediately before deletion.
- **Regression validation:** The focused REL-004 suite passes 77 tests and the
  full ordinary suite passes 398 tests. Changed-file Ruff and Black checks and
  `git diff --check` pass. A normal admin upload has now been validated against
  live R2 through `ProductRelease` persistence using a test artifact; live
  failure, retry, compensation, and reconciliation behavior remains
  release-environment validation.
- **Dependencies:** `REL-003`.
- **References:** [Release administration](architecture/commerce_and_delivery.md#release-administration),
  [file storage](architecture/commerce_and_delivery.md#file-storage).

#### 22. `REL-005` — Complete administrative publication

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Finding:** The visible administrative Publish control is a placeholder and
  does not execute the existing release publication lifecycle.
- **Accepted end state:** The administrative control performs the approved
  publication domain action and preserves the one-active-release invariant.
- **Required implementation boundary:** Acquire per-product database locking
  inside the publication transaction, verify storage before activation, and
  retain the existing unique active-release index as the final invariant.
- **Completed behavior:** The protected administrative Publish form invokes a
  thin route that delegates publication to `ProductReleaseService`. One
  service-owned transaction locks the release's owning `Product` row with
  PostgreSQL `SELECT ... FOR UPDATE`, loads the product's releases, verifies
  persisted R2 size and SHA-256 metadata, deactivates the prior active release,
  activates the selected release, and initializes `released_at` only when it is
  absent. Re-publishing the current release re-verifies storage and preserves
  the existing timestamp. Expected failures render safe administrative
  messages and leave publication state unchanged.
- **Regression validation:** The focused release publication and upload suites
  pass 55 tests, the broader release/admin regression set passes 64 tests, and
  the full ordinary suite passes 412 tests. PostgreSQL SQL compilation confirms
  `FOR UPDATE OF products`; the partial unique active-release index remains the
  final invariant. Changed-file Ruff and Black checks and `git diff --check`
  pass. The normal admin Publish action has now been manually validated for the
  live-R2 test release, including its active/current UI state and release
  timestamp. Live PostgreSQL blocking and failure-path behavior remain
  release-environment validation.
- **Dependencies:** `REL-004`.
- **References:** [Release administration](architecture/commerce_and_delivery.md#release-administration).

#### 23. `DOC-002` — Define the port configuration contract

- **Source:** Confirmed Defect; architecture decision: Accepted with Design
  Change.
- **Finding:** Active configuration and documentation use several port values
  without consistently defining whether they are application, host, development,
  or production bindings.
- **Accepted end state:** Every documented port has an explicit purpose,
  environment scope, and precedence, and startup instructions agree with that
  contract rather than forcing all environments to use one value.
- **Completed behavior:** Operations documentation defines process environment,
  selected environment file, and `Settings` default precedence. It distinguishes
  the `8000` fallback application port, normal local `8800` application port,
  production-internal `4000` application port, PostgreSQL `5433 -> 5432`
  host/container mapping, and frontend development origin `5173`. The example
  environment and README commands now use the normal local workflow without
  changing Python defaults or deployment architecture.
- **Validation:** Active repository port references were reviewed against the
  contract, README commands use the configured local listener, and
  `git diff --check` passes.
- **Dependencies:** `SEC-004` and `SEC-006` should stabilize the production
  configuration boundary first.
- **References:** [Operations development commands](operations.md#development-commands),
  [configuration completion rule](operations.md#configuration-completion-rule).

#### 24. `DOC-003` — Align Calendly lifecycle claims

- **Source:** Confirmed Defect; architecture decision: Accepted.
- **Historical finding:** Active documentation described Calendly lifecycle
  synchronization as implemented before the HTTP webhook transition had
  request-level durability validation.
- **Accepted end state:** Active documentation describes only the Calendly
  lifecycle behavior that has been confirmed through persistent request-level
  validation.
- **Completed behavior:** The Calendly webhook HTTP route owns the successful
  request transaction, commits after processing succeeds, and returns HTTP 204
  only after the commit. Lower-level lifecycle services remain flush-only. A
  request-level regression confirms the booked entitlement through a fresh
  independent database session after the request session closes.
- **Remaining external validation:** Confirm the Calendly subscription status.
  Verify live webhook delivery, processing, and the resulting entitlement state
  under the [consultation release checks](#refund--cancellation-policy-and-consent--mandatory-pre-sale-gate).
- **Dependencies:** `CONS-001` and `SEC-005`.
- **References:** [Current consultation state](current_state.md#current-project-state),
  [Calendly webhook architecture](architecture/consultations.md#webhook-boundary).

## 5. Expected Release Gaps

**Final disposition:** the owner authorized commercial release on 2026-12-21
following the [final release closeout](#2026-12-21-final-release-closeout).
Earlier requirements and partial-validation descriptions below are retained
as evidence of the original acceptance plan, not an active pre-sale backlog.
The final decision explicitly accepts the listed residual validation limits
without claiming that unperformed scenarios passed.

The following work is mandatory before the first public commercial release, but
it is planned release completion rather than remediation of existing backend
defects.

### Pre-deployment release sequence

Functional Freeze and the completed Gate 3 / R45 acceptance set the
pre-deployment scope. Follow the [four-stage production rollout](#gate-4--production-deployment-and-live-integration-validation)
and use [current state](current_state.md#3-production-deployment-and-live-validation)
for the stage reached. Each release gate retains its criteria.

The R01–R55 static repository mapping against `cd5190b` is complete and accepted.
Its authoritative statuses, approved D1–D6 outcomes, implementation groups and separate
validation/operational work are in
[current state](current_state.md#release-uiux-implementation-mapping). Completion
of analysis is not runtime/provider validation or closure of a release gate.
G1's accepted language/navigation scope is implemented and regression-validated
as recorded in current state. G2A and the accepted G7/G8 first-five-block Landing
scope are also implemented and regression/browser-validated. G9 completes R07
under approved D1 and is locally validated. Gate 3 / R45 pre-deployment UI/UX acceptance was completed on 2026-11-23.
Production integration and operational validation remain open under Gate 4.
G5 About/Products presentation is implemented and web/browser-validated. G6 now
completes R18's compatibility link and implements the grouped FAQ foundation,
R31 and R47. R30 now renders all five FAQ groups. G10 completes the
pre-purchase compatibility disclosures under R32.
R01–R55 define the recovered/agreed scope: proceed through bounded implementation
groups rather than mining old chats or adding speculative features.
Ordinary enhancements go post-release; genuine defects, architecture conflicts,
legal blockers, security and correctness issues may still be escalated. R55 is
explicitly deferred and must not become a release requirement.

#### Gate 1 — SmartBudget release candidate and customer materials

**Owner-completed content work:** workbook revised for ActiveX onboarding and
blocked-state guidance; RU Walkthrough revised; EN Walkthrough revised; RU ZIP
rebuilt; EN ZIP rebuilt. These are owner-confirmed facts, not independent artifact
validation in this sprint. Do not schedule their rebuild as outstanding work.
The bilingual Walkthrough remains the detailed customer guide; a separate Product
Description is intentionally excluded as redundant.

**Owner-verified product validation:** installed desktop Microsoft 365 for
Windows, Microsoft Excel 2608, Click-to-Run, Current Channel. This newer evidence
supersedes the older pending Microsoft 365 statement; Codex did not independently
reproduce it. Final ActiveX guidance now reflects user-controlled Office settings,
Safe Mode retained, required Excel restart/recheck and corporate restrictions.
32-bit Excel was not separately practically reproduced. This is internal
release-validation evidence; the public supported product matrix includes both
32-bit and 64-bit Excel without claiming independent reproduction of every
supported combination during G6. No guarantee of future Excel releases is inferred.

**Review artifact validation:** the rebuilt RU/EN ZIPs passed the Gate 2
artifact checks below.

#### Gate 2 — Review ProductRelease artifact replacement

**Completed on 2026-11-06 for `smartbudget_review` (R48).** PostgreSQL catalog
inspection found only SaleItem and DownloadEntitlement inbound foreign keys,
with zero references to either old row. A complete rollback snapshot was saved
outside the repository before both old rows were removed in one review-only
transaction. The rebuilt archives were uploaded and published through the
normal Admin workflows under `product-releases-review-20261026`.

Independent read-only verification passed for active RU release **3** and EN
release **4**, both version **1.0**. Each SKU has exactly one release and one
active release. Size and SHA-256 matched from each local rebuilt ZIP through
the persisted row, R2 HEAD metadata, and actual downloaded bytes.
See [current-state artifact evidence](current_state.md#1-rebuilt-review-releases-verified).

After independent verification that both old review objects had zero
`ProductRelease` references, the owner confirmed targeted manual deletion of
both objects (fingerprints `9d9dc76b9c29aa53` and `c6796b51c7675889`) through
the Cloudflare R2 Dashboard. The broad `--delete-orphans` mode was not used.
The verified active RU and EN version 1.0 objects remain current.

Gate 3 / R45 pre-deployment UI/UX acceptance was completed on 2026-11-23.
Gate 2 artifact validation remains scoped to the dedicated review environment.
Production deployment and live integration validation remain open.

#### Gate 3 — SmartBudgetSite UI/UX implementation and repeat review

G3 Feedback polish (R24–R27) is implemented and focused-validated. The
[current-state evidence](current_state.md#g3-feedback-polish-and-validation)
covers neutral topic/reset, review verification, native upload, and accessible
submission status in RU/EN desktop and mobile checks.

G4 Reviews visibility (R28–R29) is implemented and focused-validated. The
[current-state evidence](current_state.md#g4-reviews-visibility-and-validation)
covers exact-SKU Landing visibility and the single localized empty message.

G14 publishes the approved RU/EN Purchase and Delivery FAQ, displays expiry
in the browser timezone with a UTC fallback, and explains expired-link support
while preserving Feedback prefill. Local pytest and Chromium checks passed.
Deployed delivery validation remains open, including real interrupted
and repeat downloads.

**Completed — pre-deployment UI/UX acceptance (2026-11-23, R45).**

The owner completed the final visual review of public pages and Admin,
including RU/EN desktop and mobile layouts and keyboard accessibility
checks for Feedback.

The complete Chromium browser regression suite passed 73 tests.
The ordinary backend regression suite passed 1,241 tests, with
14 PostgreSQL integration tests intentionally skipped because they
require explicit opt-in.

The approved UI/UX changes are implemented, reviewed, and committed.
No unresolved release-blocking UI/UX defects were identified.

Gate 3 and R45 are closed for pre-deployment UI/UX acceptance.
Production deployment, live integrations, real payment and delivery
journeys, and operational validation remain open under their
respective release gates.

G5 uses the complete approved About biography and a restrained catalog-driven
Products card with three capabilities and Windows/local-data/one-time-purchase conditions.
R17/R18/R19 are implemented, including the G6 link to the actual FAQ compatibility
section. G6 renders the approved four-question overview and seven-question
Before You Buy group with final manual ActiveX/restart guidance and approved
Microsoft links. R31/R47 are implemented. G14 and G15-C2 add the Purchase and
Delivery and Support and Refunds groups. The eight-question Consultations
group completes R30. See the [local verification](current_state.md#r30-consultations-faq).
G10 is implemented and locally validated for the product purchase flow. Buy
shows equal language cards and the optional add-on terms. Checkout shows the
selected items and composition-sensitive delivery information. Both surfaces
include the compact compatibility disclosure. R23, R34 and R49 retain their
standalone, catalog validation or policy dependencies as recorded in current state.
G11 is implemented and locally validated for server-side standalone consultation
payment initiation and paid reconciliation. The separate service/provider
mapping was verified on isolated PostgreSQL. G12 implements the RU/EN public
Consultations catalog and standalone Checkout on that boundary. R06 is
implemented. R38 remains Partial pending guest access, screen sharing, and
meeting-platform fallback checks. See the [live customer-journey gate](#gate-4--production-deployment-and-live-integration-validation)
for the remaining integration checks.
Owner-verified Microsoft 365 validation is bounded to Excel 2608,
Click-to-Run Current Channel on Windows; both Excel bitnesses are not
claimed practically validated.

Respect conditional statuses and R55's first-release exclusion.
Keep deployment, provider, legal and operational validation separate
from the completed UI/UX acceptance. Concrete findings from those
checks may justify later bounded changes.

The detailed UI/UX requirements retain the approved copy, images,
acceptance criteria and validation checklists. Apply the approved
D1–D6 decisions and validate customer-facing commitments against
actual release-environment behavior before public sales.

#### Gate 4 — Production deployment and live integration validation

The owner approved four stages. [Operations](operations.md#controlled-https-access-and-rollback)
owns execution, verification, and rollback. A usable deployment includes the
correct application, schema, approved commercial catalog, provider mappings,
and readable R2 releases. Operating Specification v1.2 prioritizes reusing
verified artifacts and consolidating recovery checks around actual customer
journeys. Repeat completed checks when a change or concrete finding justifies
it. Public availability and commercial authorization remain separate.

Production is the sole authoritative source for the live catalog, prices,
release metadata, and provider mappings. The completed one-time recovery
transfer handed production ownership of the existing commercial R2 objects.
Development and review remain test environments, and their storage operations
must leave those objects intact. [Commercial catalog ownership](operations.md#commercial-catalog-ownership)

1. **Private Deployment.** Deploy FastAPI and PostgreSQL privately. Apply and
   verify migrations, runtime configuration, persistence, backups, recovery
   prerequisites, and internal health. Keep general external application
   access closed. Verify the intended revision and private deployment evidence
   before opening controlled HTTPS.
2. **Controlled HTTPS Validation.** Activate Caddy, DNS, and HTTPS behind the
   approved temporary Caddy IP allowlist for the verified operator VPN egress
   IP. Keep provider webhook exceptions disabled. Validate SEC-012 in the
   actual topology, including proxy trust, forwarding-header
   sanitization, isolation, rate limits, HTTPS headers, capability protection,
   and effective firewall and IPv4/IPv6 exposure. Confirm default-deny access
   and provider purchase isolation before starting live validation. General
   visitor access and public sales stay closed. The owner closed Stage 2 on
   2026-11-28 with the documented POST validation deviation.
   [Production evidence](operations.md#controlled-https-deployment-evidence)
3. **Live Integration Validation.** On 2026-12-04, the owner authorized
   public HTTPS visitor access for live validation. Caddy is running and the
   public site is reachable by ordinary visitors. The existing checkout and
   provider webhook routes remain exposed under the production perimeter and
   require end-to-end validation. Verify Lava.top, Calendly, R2, Resend,
   required customer journeys, operational monitoring, recovery, and applicable
   release gates. Record owner-authorized validation purchases and refunds as
   tests. Any purchase by an ordinary customer during public validation is a
   real order and must be fulfilled under normal customer obligations. Keep
   provider purchase isolation in place before the official launch.
   Public visitor access for validation does not itself authorize the official
   commercial launch.

4. **Public Commercial Release.** Complete all applicable mandatory release
   gates and the final [Release Readiness Review](operations.md#release-readiness-review).
   Obtain explicit owner authorization for the official public commercial launch.
   The validation opening may already expose visitor pages, both checkout flows,
   and provider webhooks; this does not establish the commercial launch. Reconfirm
   the final public configuration and security controls, retain the restrictive
   rollback point, and record the UTC commercial launch cutoff for
   [Product Refund Rate](architecture/commerce_and_delivery.md#refund-scope-and-analytics).
   Pre-release test payments and refunds remain excluded under those rules.
   [Activation and rollback procedure](operations.md#controlled-https-access-and-rollback)

The 2026-12-01 commercial recovery checkpoint verified the healthy corrected
app, committed catalog transfer, all four Lava.top mappings, and R2 archive
read, size and SHA-256 checks for both v1.0 releases. Caddy was stopped at
that checkpoint. On 2026-12-04, the owner authorized public HTTPS visitor
access for live validation and Caddy was started. This does not authorize the
official commercial launch.
[Production state](current_state.md#3-production-deployment-and-live-validation)

Live customer journey validation remains open under REL-001 and should resume
in a dedicated authorized validation session. The Feedback workspace deployed
on 2026-12-07 after the read-only legacy-category check. The owner closed that
sprint after production smoke and visual checks, with live Feedback operation
checks deferred until genuine customer requests. See the [workspace
closeout](current_state.md#feedback-purchase-and-download-support-workspace-closeout).
Reuse completed infrastructure preparation unless a concrete defect or changed
prerequisite warrants repeating it.

1. **Public HTTPS validation opening.** Completed on 2026-12-04. The owner
   authorized general visitor access for live validation; Caddy is running.
   Production browser acceptance has partial evidence: public pages and both
   purchase flows were exercised, but browser return failed after both payments.
   Keep ingress available during the authorized validation activity; stop Caddy
   on a material failure or if the owner elects to close validation ingress.
   [Controlled HTTPS procedure](operations.md#controlled-https-access-and-rollback)
2. **Live customer journeys (`REL-001`).** The product-only purchase, provider
   confirmation, customer email, protected download, archive opening, workbook
   launch, and Onboarding were verified on 2026-12-04. Standalone consultation
   payment and booking-email delivery were also verified. See the customer-facing
   [booking and rescheduling evidence](current_state.md#production-consultation-booking-and-rescheduling)
   and complete the [remaining consultation checks](#refund--cancellation-policy-and-consent--mandatory-pre-sale-gate).
   The failed browser return in both purchase flows remains open under
   [REL-001](#commerce-and-fulfillment-rel-001). Continue unrelated release
   work while awaiting Lava.top clarification. Lava.top webhook delivery was
   verified from provider event history on 2026-12-18; see REL-001. Keep test activity separate from
   commercial sales. [End-to-end journeys](operations.md#required-end-to-end-journeys)
3. **Mandatory pre-sale checks.** Complete financial validation and
   release-environment acceptance. The owner-approved initial MVP legal and
   market-risk assessment is complete (2026-12-04) and is not an open release
   gate. Verify access to the configured seller and refund pages. Close the
   applicable SEC-012, SEO-001 and UX-001 checks for the final public system.
   [Configuration and policy](operations.md#configuration-completion-rule)
4. **Operational readiness and authorization.** Verify live business-event
   processing and Better Stack monitoring for the newly installed jobs.
   Complete remaining `REL-002`, `OPS-001`, and G13D obligations.
   Complete the final readiness review and obtain the owner's commercial
   authorization before recording the UTC launch cutoff. [Operational readiness](#operational-readiness--mandatory-pre-sale-gate)

#### 2026-12-13 deployment validation boundary

The production deployment of WQ-020, WQ-022, WQ-018, and WQ-019 passed
infrastructure and operational validation. The cancellation dispatcher check
covered an empty queue. The subsequent WQ-024 deployment also passed
infrastructure and operational validation, including empty-queue execution
of the Incident Scanner and Alert Dispatcher.
[Initial deployment evidence](operations.md#2026-12-13-production-application-deployment-evidence)
and [WQ-024 deployment evidence](operations.md#2026-12-13-wq-024-deployment-evidence).

On 2026-12-14, the owner deployed `cf6e5853f392158419a4c909e877e672388c2e08`
as an app-only release-remediation update. The application and database were
healthy, Alembic remained at `d24bc8f741e6`, the required public smoke checks
passed, all nine systemd timers were active after restoration, and no systemd
units were failed. This deployment evidence is recorded in
[Operations](operations.md#2026-12-14-final-release-remediation-deployment-evidence).

The owner has explicitly declined further production test purchases. Four
production purchases have already been completed (two EUR and two RUB). Do not
create additional paid test transactions for this review. Use the existing
Sales, payment, email, booking, and refund evidence where it proves the relevant
scenario; keep any scenario that cannot be established from existing evidence
open rather than manufacturing another transaction or incident.

The owner approved deferring additional dedicated paid validation transactions
for these changes. Use existing Production evidence and focused regression
coverage; collect only the remaining observations during subsequent applicable
customer journeys:

- [ ] Live Calendly Share creation with the new naming convention (WQ-020).
- [x] Live delivery of the administrator cancellation email for a verified
  final cancellation (WQ-022). The active user-scoped Calendly subscription
  includes both subscribed event types. Sale #6 / entitlement #2 and
  Cancellation Notification #1 establish Production processing and successful
  Resend delivery in one attempt. See the [Production Calendly webhook
  validation checkpoint](current_state.md#production-calendly-webhook-validation-checkpoint-2026-12-14).
- Focused regression coverage in
  `tests/test_consultation_cancellation_notifications.py` covers reschedule
  suppression, repeated final-cancellation delivery, concurrent duplicate
  insertion, and final cancellation after multiple reschedules. These edge
  cases have not been separately observed as Production replay/reschedule
  events; do not manufacture such events or paid transactions for closeout.
- [ ] Live email-client rendering of the compact purchase email buttons (WQ-019).
- [ ] Live receipt delivery with the revised refund acknowledgement (WQ-018).
- [ ] Live Share provisioning failure incident, administrator notification,
  and resolution after verified recovery (WQ-024), when an applicable
  event occurs. Do not manufacture production incidents for this closeout.

Existing release gates and commercial authorization requirements continue to apply.

### Operational readiness — mandatory pre-sale gate

The first public commercial release requires operations that minimize routine
manual administration, give timely alerts, support safe recovery, and reliably
meet customer obligations. Production job installation, initial execution,
and the Telegram and SMTP transport tests are recorded in
[Operations](operations.md#production-operational-job-evidence). Live processing,
scheduled Purchase Email Recovery, and external monitoring remain open.

- Validate [G13D](#g13d--purchase-delivery-monitoring), including the external
  heartbeat and critical alert paths.
- Validate [refund operations](operations.md#pre-release-refund-operations)
  under R42 and R53, including request evidence, accurate amounts, verified
  provider outcomes, and customer follow-up. The operator performs Lava.top
  refund initiation manually.
- Complete the remaining live checks in the [Consultation Capacity Management deployment checklist](operations.md#consultation-capacity-management-production-deployment-checklist).
  Production has a limit of 4 and warning threshold of 3, capacity alerts are
  enabled, and the Alert Dispatcher completed a scheduled pass.
  - [ ] Verify the seeded capacity row and that the web and dispatcher contexts
    share the effective thresholds during live validation.
  - [ ] Verify live RU/EN checkout blocking and reopening, durable Admin
    suspend and resume, and fulfillment of a previously initiated payment
    at the limit.
  - [ ] Verify live warning and exhaustion alert delivery, including
    successful Telegram delivery and administrative SMTP fallback after a
    controlled Telegram failure.
- Rehearse recovery and confirm that routine operator work is supported by
  the approved automation and procedures.

Speculative tooling and optional enhancements remain outside this gate. After
launch, primary development returns to SmartBudget Excel.

### Refund / cancellation policy and consent — mandatory pre-sale gate

**Owner-approved initial MVP legal and market-risk assessment complete;
release-environment acceptance remains open.**
The owner approved D4 at product and architecture level. Use the
[approved refund rules](architecture/commerce_and_delivery.md#approved-refund-rules-and-customer-requests-d4)
and [supply-consent and seller-information boundary](architecture/commerce_and_delivery.md#public-refund-policy-and-supply-consent-boundary).
The November 14 publication candidate supersedes the recovered October 28
policy, which remains in Appendix A. All completed payment activity to date
is test evidence. Commercial sales have yet to begin.

Before paid public sales:

- The [2026-12-05 production checkpoint](current_state.md#consultation-disposition-checkpoint---2026-12-05)
  verifies the R42 original-provider full refund for standalone consultation
  Sale #4. Validate the product-only refund path and the operator procedure
  for exceptional or historical cases. Bundle item accounting,
  multiple refund operations and automated alternative payouts are deferred
  under the first-release amendment. R42a persists `Sale.paid_at` on authoritative
  payment confirmation. R42b implements the standalone window assessment.
  R42c displays it for operator review on the protected Admin Sale Detail page.
  Validate operational use of the
  [voluntary refund clock](architecture/commerce_and_delivery.md#voluntary-smartbudget-refund-eligibility-clock),
  including idempotent confirmation and manual review of legacy paid Sales
  without a timestamp. Apply migration `1c6ea8b50d37` in the release
  environment and verify that legacy confirmation methods remain unknown.
  R42 production validation remains open.
- The [manual alternative refund procedure](operations.md#manual-alternative-full-refund)
  is implemented locally. Before launch, verify the protected Admin forms
  and rejection of an unverified transfer in the release environment. Retain
  local regression evidence for successful alternative confirmation, replay,
  method-switch rejection, consultation disposition, and independent purchase
  access. Record live alternative confirmation on the first genuine
  customer case. Settlement requires separate evidence.
  A real alternative bank transfer is not a pre-release requirement.
  Do not create an artificial customer or refund transaction to validate
  this scenario. Perform live alternative-transfer validation on the first
  genuine customer case and retain the operational evidence.
- R53-1 implements bilingual `/refund-request` intake, CSRF protection,
  idempotent persistence, protected Admin visibility and post-commit receipt
  attempts. Development and review PostgreSQL schema checks are complete
  per owner verification. Verify deployed receipt delivery, privacy and
  continued intake after the voluntary deadline. R53-3 implements durable
  customer receipt retry locally. Validate its deployed scheduler, SMTP
  acceptance and customer receipt delivery. R53-2 is locally
  implemented and independently validated. It provides a durable Telegram-first
  operator outbox with administrative SMTP fallback and timer templates. Validate
  the deployed flag and schedule, channel retries and acceptance evidence, pending
  request visibility, and operational follow-up. For R53-4A, the owner verified
  the Gmail draft, manual reply, and separate response and closure actions for
  [Refund Request #1](current_state.md#consultation-disposition-checkpoint---2026-12-05).
  R53-4B implements deadline calculations and daily operator reminders locally.
  On 2026-11-20 the owner supplied
  and verified command outputs for development `smartbudget` and review
  `smartbudget_review` on PostgreSQL at `localhost:5433`. Both upgraded from
  `1c6ea8b50d37` through `6e4f8c2a9b17` to `9f3b1a7c2d84` (head).
  `alembic check` reported `No new upgrade operations detected.` in both databases.
  Pre-migration custom-format backups passed `pg_restore` archive checks and
  the copied files matched by SHA-256. No database restore was performed.
  The 2026-11-23 post-migration production archive restored at revision
  `9f3b1a7c2d84`. Confirm the target database revision before enabling
  the production jobs. Verify that historical
  requests remain pending and both actions retain their original UTC timestamps
  on replay. Validate [reminder scheduling](operations.md#refund-request-deadline-reminders),
  Telegram/SMTP delivery and fallback, suppression after response or closure,
  restart coalescing, and independent Better Stack heartbeat failure detection
  in the release environment. R53 release validation remains open. Keep money
  movement operator-controlled.
- R39-A adds single-use Share provisioning and verified reconciliation.
  Production verification on 2026-12-14 confirms booking-to-entitlement
  linkage, persisted entitlement disposition, and processing of both
  subscribed Calendly event types. The active user-scoped subscription
  contains `invitee.created` and `invitee.canceled`; Sale #6 / entitlement #2
  and Cancellation Notification #1 provide Production evidence for booking
  reconciliation, verified final cancellation, and delivered administrator
  notification. See the [Production Calendly webhook validation
  checkpoint](current_state.md#production-calendly-webhook-validation-checkpoint-2026-12-14).
  The owner completed a live reschedule, but the reviewed evidence does not
  independently reconstruct the full original-to-successor Event/Invitee URI
  chain; retain that sub-check as open. Focused regression tests cover
  reschedule suppression and replay deduplication; do not create another
  Production booking or paid transaction for this purpose. Validate
  post-window behavior and the R39-B expiry revocation timer and provider
  outcomes in the release environment.
  R39-C adds early revocation and cancellation coordination for full-Sale
  refunds, including the audited Calendly verification exception.
  The [2026-12-05 production checkpoint](current_state.md#consultation-disposition-checkpoint---2026-12-05)
  records the independently verified Calendly cancellation and the accepted
  Admin refund flow for Sale #4. Validate the remaining disposition outcomes
  and pre-refund checks, including operator follow-up on failure and outage
  handling against mandatory deadlines. Preserve booked-entitlement evidence.
- On 2026-11-20 the owner deferred [R50 implementation](release_uiux_requirements.md#r50--conditional-immediate-supply-consent)
  until a concrete legal requirement is established. This remains an
  implementation decision, not an open legal-review gate. On 2026-12-04 the
  owner confirmed completion and acceptance of the initial MVP legal and
  market-risk assessment. R50 remains deferred for the approved launch scope.
  Reopen this assessment only upon a concrete new requirement or a material
  change to target markets, seller status, product behavior, payment flows,
  hosting, data flows, or applicable law. The voluntary 14-day refund policy
  and mandatory customer rights remain in force.
- G15-A implements the bilingual seller-information page and conditional neutral
  footer link. The owner configured the production seller details. Production verification
  passed on 2026-12-21 in both locales, including the footer link and populated
  seller details and support address.
- G15-B implements the bilingual refund policy page and footer link,
  including the November 20 amendments in §§5 and 7 and the seller link in §9.
  The production [publication date setting](operations.md#configuration-completion-rule)
  is **2026-12-01**. Production verification on 2026-12-21 confirmed that
  date, both locales, policy links, and all 109 approved Appendix B text
  blocks in each language.
- G15-C1 implements the bilingual refund and seller disclosures in product
  and standalone consultation Checkout. The summaries remain visible with
  incomplete configuration, and each link appears when its page is available.
  Production verification on 2026-12-21 confirmed the approved summaries
  and both legal links in all four product/consultation locale combinations.
- G15-C2 implements the five-question bilingual Support and Refunds FAQ. The
  refund request form remains linked regardless of policy availability. The
  policy link appears when the policy is available. Production verification on 2026-12-21 confirmed both links and the
  approved summaries in both locales.
- G15-C3 implements the approved RU/EN refund and cancellation summaries in
  product-only and standalone consultation purchase emails. Production verification on 2026-12-21 confirmed the required summaries,
  absolute HTTPS policy URL in plain text and clickable policy title in HTML
  in four existing purchase emails (RU/EN product and consultation, December
  4 and 13). Use the
  [purchase-email cutover check](operations.md#g13-purchase-email-template-cutover)
  before changing templates or policy availability in the release environment,
  as either can change the payload of an unresolved send.
- Before public sales, verify that the published policy matches the
  [owner-approved policy candidate](release_uiux_requirements.md#appendix-b--approved-refund-policy-publication-candidate)
  and aligns with Checkout, FAQ, purchase email and actual operations, including
  the R44 service targets of 3 business days for an initial response,
  normally 5 for review, and an estimated bank settlement of up to 10. Mandatory
  deadlines take precedence. Verify the approved R54 wording and keep R55
  exclusions.
- Follow the [international MVP market strategy](product_positioning.md#international-mvp-market-strategy).
  On 2026-12-04 the owner confirmed completion and acceptance of the initial
  MVP legal and market-risk assessment for the approved launch scope, including
  the planned seller, payment, tax, hosting, and personal-data arrangements.
  VAT/GST automation, a payment-provider change, additional tax infrastructure,
  and hosting migration remain deferred; Merchant of Record status and automatic
  international VAT handling are not claimed. Reopen the assessment only upon
  a concrete new requirement or a material change to target markets, seller
  status, payment flows, hosting, data flows, product behavior, or applicable
  law. Paid external legal counsel is not a mandatory release gate under the
  owner’s decision.

The approval records the owner’s product and architecture decisions. It does
not establish legal compliance or external provider validation.

### Commercial terms consistency

D6 approves indefinite use of the purchased release, separate purchases for new
commercial releases, and the ordinary-support and paid-consultation boundary.
Apply the [approved commerce terms](architecture/commerce_and_delivery.md#release-updates-and-support-d6)
consistently in the EULA/licence, website, purchase terms, FAQ and other
customer-facing materials. The 2026-12-21 production review confirmed the public D4/D6 terms, including
indefinite use of the purchased release, separate purchases of new releases,
ordinary support versus paid consultation, the 24-hour download-link limit,
the 14-day booking window, and the agreed refund summaries. R44 publication
of the 3/5/10-business-day distinctions and R54 policy wording were verified
against the approved candidate. Separate operational validation remains open.

The supplied bilingual workbook EULA source was reviewed for consistency.
It does not explicitly state the D6 indefinite-use and new-release terms or
the R54 stop-use/delete obligations after a full product refund. No direct
contradiction was identified. On 2026-12-21 the owner accepted the wording
omissions as non-blocking and deferred explicit EULA amendments until the
next planned SmartBudget release. The currently distributed workbook and
archives remain unchanged; no R2 replacement or new payment/refund test is
required solely for this review. No independent extraction from the
distributed workbook or independent legal certification is claimed.

**Commercial Terms & Refund Policy Review is complete for the approved
scope.** G15-A/B/C1/C2/C3 production publication checks passed; the EULA
wording remains a deferred improvement, not a fully satisfied requirement.
This conclusion does not close the separate R42/R53 operational checks or
other outstanding release validation. The owner-approved launch prices
remain database-owned at runtime.

### Commerce and fulfillment (`REL-001`)

The owner-approved [first-release sales model](architecture/commerce_and_delivery.md#first-release-sales-model-amendment)
supersedes earlier bundle launch requirements. Before public sales:

- The default-off `BUNDLE_CHECKOUT_ENABLED` flag, RU/EN public UI suppression,
  and server-side rejection before Sale or invoice creation are implemented.
  Verify the release configuration and deployed behavior. Preserve historical
  bundle processing and regression coverage.
- Validate the live product-only and standalone consultation journeys as
  separate Sales and payments, including fulfillment, purchase email, protected
  access, and standalone capacity safeguards. On 2026-12-04, the owner completed
  real production purchases for EUR 35 product and EUR 69 standalone
  consultation; Lava.top confirmed both payments and SmartBudgetSite delivered
  both customer emails. Product protected download, both archive files,
  workbook launch, and Onboarding were verified. Browser return failed after
  both payments. Standalone capacity safeguards and the
  [remaining consultation checks](#refund--cancellation-policy-and-consent--mandatory-pre-sale-gate)
  remain open. Prior bundle smoke evidence is historical and does not close
  these checks.
- Launch with a fresh production database. Keep development and review Sales
  in their original environments.
- Deliver and verify Product Refund Rate from authoritative production records.
  Document the commercial launch date and time in UTC. Include confirmed
  product sales at or after that cutoff and their confirmed product refunds.
  Exclude consultation-only refunds and verify that pre-release production
  test payments and their later refunds are outside the calculation.

Partial integration validation is complete: the normal admin upload and Publish
path reached live R2, persisted a test `ProductRelease`, and activated it. A
manual live Lava.top smoke run through SmartBudgetSite services then resolved
the current catalog price, active release, and provider offer; created a pending
`Sale`/`SaleItem`; called the real invoice API; and persisted the returned
invoice ID in `Sale.external_payment_id`. The hosted payment URL was not printed.
The test release and current catalog amount are not final commercial release or
pricing claims.

The public checkout posts a single-use form attempt, customer email and explicit
currency. Product checkout also posts the selected consultation state.
Server-side orchestration re-resolves every authoritative commerce value,
persists separate product and optional consultation snapshots, derives the
sale total from those items, and
returns HTTP 303 to the hosted Lava.top checkout. The shared invoice path
sets localized success, failure, and cancellation return URLs. The result page
displays only the stored payment status for the exact Lava.top invoice ID.
Unknown results receive neutral guidance. Checkout initiation errors provide
an explicit path to open a fresh form. Local tests cover mocked invoice
creation, browser returns before and after confirmation, and privacy headers.

Live production validation on 2026-12-04 confirmed separate EUR 35 product
and EUR 69 standalone consultation payments. Lava.top buyer and seller emails
arrived, and SmartBudgetSite delivered the product download and consultation
booking emails. The product archive was opened and the workbook and Onboarding
were verified. However, the browser did not return to `/payment/result` after
either payment; the consultation success overlay had no visible close control.
This is a reproduced release gap tracked as WQ-009. WQ-012 is closed as an unconfirmed, non-blocking descriptor observation.
No corrective implementation or dedicated test payment is required; reopen
only if new concrete evidence becomes available. See the
[diagnostic outcome](current_state.md#first-live-customer-journey-checkpoint---2026-12-04).
The observed multi-second checkout wait had no processing feedback (WQ-013).
Processing feedback and per-form duplicate protection are now implemented locally.
See the [local checkout and download validation](current_state.md#checkout-and-download-ux-hardening).
The subsequent [SEC-012 public perimeter review](#public-deployment-perimeter-sec-012)
records verified controls and deferred runtime validation.

**WQ-009 — Awaiting external clarification.** The initial investigation
confirmed that SmartBudgetSite supplies `successful_return_url`,
`failure_return_url` and `cancel_return_url`. On 2026-12-06, a technical
support request was sent to `support@lava.top` about hosted checkout
redirection, `invoiceId` propagation, and the missing close control on the
success overlay. As of 2026-12-07, the verified email thread contained no
reply. On 2026-12-18, the owner sent a focused follow-up asking whether Lava.top
appends `invoiceId` and `status` automatically or requires additional configuration.
The root cause remains unconfirmed and the browser-return gap remains open under REL-001.

The 2026-12-13 review confirmed successful EUR and RUB purchases. The observed
return was `/payment/result?lang=ru` without `invoiceId` or `status`. A separate
read-only production request with a valid invoice ID for an existing paid
Sale correctly showed payment confirmation. The local remediation retains
exact lookup and gives neutral purchase information when an invoice cannot be
identified. Provider parameter propagation and its cause remain unverified
under REL-001.

On 2026-12-18, bounded read-only production validation of the deployed
Payment Result page passed: missing invoice ID returned neutral information
in RU and EN; an unmatched valid-format UUID with `status=success` returned
neutral information in EN; a known paid invoice showed confirmed payment and
sent-email copy in both locales. Switching language from a known paid result
intentionally removed the invoice ID and returned neutral information, matching
the route and privacy regression tests. This is separate from the initial
Lava.top browser return. No new payment was made. Payment Result rendering is
verified for these scenarios; provider parameter propagation and the remaining
REL-001 obligations are not closed by this check.

The first authoritative confirmation and fulfillment slice is implemented:
authenticated Lava.top Payment-result events and explicit invoice lookup share
one provider-independent reconciliation path, and success atomically creates
all product/consultation entitlements. Conflicts remain operator-visible and do
not rewrite terminal history.

Server-to-server reconciliation has now been validated against a real 50 RUB
payment: Sale #6 moved from pending to paid, received exactly one product
download entitlement and no consultation entitlement, and repeated
reconciliation was idempotent. The earlier Sale #5 correctly remained pending
when Lava.top reported a non-terminal invoice; its status was not forced.
On 2026-08-11, real Sale #7 was also authoritatively reconciled through the
manual path; its purchase email was sent through Resend, protected product
access opened, and the protected download completed successfully.
On 2026-08-14, real Sale #8 validated a 100 RUB bundle payment (50 RUB product
plus 50 RUB consultation). Lava.top reported the invoice as `COMPLETED`; manual
reconciliation changed the Sale to paid and made exactly one product entitlement
and one consultation entitlement available. The purchase email was sent and
both protected access pages opened. This did not exercise live webhook delivery
or a browser return from Lava.top.

The founder-operated Lava.top full-refund workflow is implemented without an
undocumented provider API. A unique provider-independent `RefundOperation`
records pending intent and immutable Sale/provider snapshots; only an explicit
post-provider verification acknowledgement atomically confirms the refund,
marks the Sale refunded, and revokes future product and consultation access
while preserving historical entitlement and provider metadata. On 2026-08-14,
the founder executed that complete workflow against real bundle Sale #8: Lava.top
showed the full 100 RUB refund, `SENT`, and a refund date; explicit SmartBudgetSite
confirmation changed the Sale to refunded; and both old product and consultation
capabilities were denied. `SENT` does not establish final bank/card settlement
or an API/lookup/webhook contract.

The focused refund service, Admin, locking, protected-access, and schema-parity
suite passes 54 tests, and the full ordinary suite passes 615 tests.

`REL-001` remains incomplete. The 2026-12-04 product-only and standalone
consultation transactions provide live production evidence of provider-confirmed
payment and SmartBudgetSite customer-email delivery; product protected download
and workbook launch are verified. On 2026-12-18 the owner reviewed Lava.top
Webhook history for SmartBudgetSite Production: four Successful payment events
(two on 2026-12-04 and two on 2026-12-13) were marked DELIVERED, matching the
number and dates of existing production test purchases. Provider-side live
webhook delivery is verified. The current handler returns HTTP 204 after
successful reconciliation processing; the history does not identify which
processing path first transitioned each Sale to paid. No event was resent and
no new payment was made. Browser-return parameter propagation and remaining
operational recovery checks are still open. Earlier manual product-only and
bundle reconciliation evidence remains historical.

The 2026-12-18 read-only production Sales Admin review showed eight records:
- Sales #3 and #7: paid product-only purchases (35 EUR and 2,990 RUB).
- Sales #4 and #6: standalone consultation purchases subsequently refunded
  (69 EUR and 5,900 RUB).
- All four completed test purchases had purchase-email status `sent` with
  one attempt; this establishes recorded sending, not independent inbox receipt.
- Three previous unpaid test attempts remained `pending`, with no purchase email.
- One new external product checkout (not initiated by the owner) remained
  `pending` at 2,990 RUB. The list showed provider-reported pending and no
  purchase email. Its detail showed no `paid_at`, no refund operation, no refund
  eligibility, and purchase-access recovery blocked. No separate entitlement
  database inspection was performed. This is checkout-attempt evidence, not a
  confirmed commercial sale. No production record was changed.

The review corroborates the four delivered provider events by count and date,
without proving which path first confirmed payment for each Sale.

The purchase-email workflow, Resend adapter, stable-key retry behavior, and
protected Admin retry controls have automated fake-transport coverage.
Remaining work is:

- retain the verified provider webhook delivery history; resend and conflict
  operations remain unverified in live production. Reuse existing automated
  regression evidence and observe genuine applicable events without creating
  artificial production transactions;
- provider tracking/link-rewriting configuration, reconciliation-required
  operator path, and scheduled/monitoring/recovery behavior; the four recorded
  first-attempt purchase email sends corroborate the verified purchase journeys
  but do not validate retry or recovery paths;
- RUB and EUR product-only and standalone consultation payments are evidenced
  by the existing production test purchases. Solo Bank compatibility for the
  currently planned foreign EUR payout destination remains unverified.

G13 implements the RU/EN purchase emails and durable order language. Before
switching templates, follow the [G13 cutover check](operations.md#g13-purchase-email-template-cutover).
Actual release-environment delivery remains open under REL-001.

New SmartBudget download entitlements default to 24 hours after payment
confirmation. The product and bundle emails, configuration example, tests,
approved G14 FAQ copy, and G13C requirement use this duration. Before public
sales, verify the effective TTL in the release environment, follow the
[template cutover check](operations.md#g13-purchase-email-template-cutover),
and publish the G14 FAQ. Previously issued entitlements keep their expiry.

#### G13B — Customer Email Correction

**Implemented locally. Production validation is required before public sales.**
Admin Sale Detail can correct the email for a paid, product-only Sale after the
founder independently verifies payment ownership. The change is audited during
download recovery. Consultation-only and mixed Sales use the
[manual support procedure](operations.md#manual-consultation-support).

#### G13C — Reissue Download Access

**Implemented. G13C production validation remains required before public sales.**
The Feedback workspace entry point deployed on 2026-12-07. Its live purchase
identification, recovery preparation and recovery-email checks are deferred to
genuine support requests under the [owner-approved
closeout](current_state.md#feedback-purchase-and-download-support-workspace-closeout).
The existing Sale Detail recovery and Resend evidence requirements below remain
open.
For the same eligible Sale, the operator can prepare a 24-hour reissue of the
exact purchased release and separately send the recovery email through Resend.
Use the [recovery runbook](operations.md#g13bg13c-purchase-access-recovery).

- [ ] Apply revision `4a2d8c71ef36` in the release environment.
- [ ] Verify an audited correction and an unchanged-email reissue, immediate
  old-token rejection, a fresh attempt allowance, and the exact release.
- [ ] Verify the separate Resend send and original purchase-email retry
  suppression. Verify the consultation-only and mixed Sale manual review path.

#### G13D — Purchase Delivery Monitoring

**Local implementation complete. Release validation open and required before
public sales.** G13D-1 local detection and PostgreSQL
incident history are complete. G13D-2a Lava.top recovery is implemented and
locally validated. G13D-2b Resend webhook delivery monitoring is implemented
and locally validated. The production endpoint is registered and live provider
validation remains open. G13D-2c safe automatic purchase-email recovery is
implemented and locally validated. Live recovery validation remains open.
G13D-3a implements the PostgreSQL notification outbox and materializer.
G13D-3b implements one-pass Telegram-first dispatch with SMTP fallback. The
production systemd units are installed, and initial runs and both transport
tests succeeded.
The Alert Dispatcher scheduled runtime was verified on 2026-12-06 after
deployment of migration `d70fa8bc2194` and the updated app. Its Feedback pass
completed with zero selected or attempted rows. No production test Feedback
was created and no real Telegram/SMTP notification was sent, so live
business-event delivery and fallback remain unverified. Scheduled Purchase
Email Recovery execution evidence remains open. On 2026-12-18, five Better
Stack heartbeats including Purchase Email Recovery and the public availability
monitor were configured and Up; failure-alert validation remains open.
[Monitoring evidence](operations.md#2026-12-18-operational-monitoring-review).
[Job evidence](operations.md#production-operational-job-evidence)

The [approved architecture](architecture/commerce_and_delivery.md#purchase-delivery-monitoring-g13d)
requires release-environment validation of bounded Lava.top recovery, Resend
webhook monitoring and replay, safe automatic purchase-email recovery,
and the 30-minute critical detection SLO under the documented evidence limits.
Validate live processing and execution metrics for the four
[G13D-3 jobs](operations.md#g13d-3-operational-monitoring-target), PostgreSQL
outbox delivery with independent SMTP and Telegram retry outcomes, external
Better Stack job heartbeats, independent public availability checks, and VPS,
PostgreSQL, and public application
monitoring. Configure and validate infrastructure monitoring during
[REL-002](#production-deployment-rel-002) after the relevant application and
database components are deployed. All G13D-3 requirements remain mandatory
before public sales. G13D and REL-001 remain open until their accepted
criteria are verified.

##### WQ-023 Lava.top batch activation gate

The owner approved a finite rollout using the existing recovery job.

1. Complete local mocked workflow, ordinary regression and isolated PostgreSQL
   migration and concurrency checks.
2. After separately authorized deployment, set `validate` and reconcile the
   approved December 4, 2026 UTC window. Verify both completed payments match
   the existing paid and refunded Sales with the correct invoice IDs, amounts
   and currencies. Verify the three unpaid Sales remain pending, fulfillment
   and purchase email are unduplicated, the semantic control succeeds, the
   checkpoint persists and alerts reflect only real operational findings.
3. Verify one subsequent scheduled daily reconciliation, checkpoint progress
   and continued payment and fulfillment guarantees. Keep aged individual
   polling active during both production checks.
4. With explicit owner approval, set `active` to suppress recurring individual
   lookups for ordinary pending invoices aged 24 hours or more. Retain the
   documented fallback, recent polling, webhook and manual reconciliation.

Stage A passed locally, including late-payment recovery. Stage B passed in
production on 2026-12-08 with unchanged Sales, entitlement and purchase-email
counts and no review evidence or incidents. Persistent `validate` mode and an
automatic historical catch-up pass were verified. Stage C passed on 2026-12-09
with the steady-state scheduled daily pass at 00:01:06 UTC, checkpoint through
December 9 00:00 UTC, aged polling retained, unchanged Sales and fulfillment
records, and no review evidence, incidents or notifications. Stage D passed
on 2026-12-09 with explicit owner approval, verified runtime `active` mode,
and a successful scheduled 16:21 UTC recovery pass with `aged_polling=false`.
The WQ-023 activation gate is complete. Live late-payment recovery and actual
provider-incident notification delivery remain externally unverified; this
closeout does not close REL-001 or waive other release gates.
The approved criterion requires no additional paid transaction or extended
observation period. See [local verification](current_state.md#wq-023-daily-lavatop-reconciliation)
and [configuration and rollback](operations.md#wq-023-daily-lavatop-reconciliation).

### Production deployment (`REL-002`)

The owner verified Stage 1 technical completion on 2026-11-28, including the
updated FastAPI deployment, PostgreSQL 16 health, migrations, and proxy network
recreation. See the
[private deployment evidence](operations.md#private-deployment-evidence-and-pending-work).
Stage 2 verified controlled Caddy ingress, DNS, HTTPS, and ACME renewal
readiness. Actual certificate renewal remains unverified. Public HTTPS visitor
access for live validation was authorized and opened on 2026-12-04; this is not
the official commercial launch.

On 2026-12-06, production was updated from `c22a3c8` to
`cfaa8ea4e5580d4cdc3a5ab121bdb4a23c12a1b8`. A pre-deployment PostgreSQL backup
completed, migration `d70fa8bc2194` was applied, and the replacement app became
healthy. PostgreSQL and Caddy remained running with unchanged container IDs.
Internal health returned HTTP 200, and the public Products catalogue remained
available through the root URL. See the detailed
[production deployment checkpoint](current_state.md#feedback-alert-deployment-checkpoint-2026-12-06).

On 2026-12-07, the owner verified deployment of the Feedback workspace at
`f5f8dbc`. The replacement app became healthy and Alembic stayed at
`d70fa8bc2194`. See the [deployment and smoke-check
evidence](operations.md#2026-12-07-feedback-support-workspace-deployment-evidence).

`REL-002` remains open for actual certificate-renewal validation, remaining
webhook/provider perimeter and live integration checks, subsequent deployment
lifecycle checks, and remaining monitoring coverage and failure-alert validation.
On 2026-12-18, the read-only operational monitoring review verified configuration
and Up status of five Better Stack heartbeats and the public HTTPS monitor,
100% reported availability over 2026-12-14 through 2026-12-18, Vultr resource
graphs and healthy point-in-time VPS/PostgreSQL diagnostics. No new collector or
paid service was approved; continuous-monitoring gaps remain open, not waived.
[Monitoring evidence](operations.md#2026-12-18-operational-monitoring-review).
[Controlled HTTPS evidence](operations.md#controlled-https-deployment-evidence)

### Backup and recovery (`OPS-001`)

Production backup installation, scheduled runs through 2026-11-28,
and an isolated restore from a SHA-256-verified automated off-site archive
were verified. The owner independently rebuilt Windows rclone access without
VPS configuration or tokens and matched the downloaded archive checksum.
The 2026-11-28 pre-deployment backup exercised local pruning. The 2026-12-01
catalog transfer reused its verified pre-transfer backup. A new pre-deployment
backup completed on 2026-12-06 before the `cfaa8ea` application update, and
another completed on 2026-12-07 before the `f5f8dbc` update. Both jobs
reported `local_pruned=1` and `remote_pruned=1`. WQ-008 manual backup cleanup
was completed on 2026-12-13. The owner confirmed seven retained local and
fifteen encrypted off-site automated archives and matching SHA-256 for the
latest pre-deployment copy before the approved cleanup. Required recovery
artifacts were retained. See the [backup runbook](operations.md#verified-production-automation-and-restore).

The [2026-12-19 backup review](operations.md#2026-12-19-backup-and-recovery-review)
verified six scheduled backups, seven local and fifteen encrypted off-site
archives, independent retention/pruning evidence, and 100% Better Stack
heartbeat availability for the observed period. OPS-001 remains open for
persistent timer catch-up, production backup failure monitoring and commercial
plan eligibility. The owner explicitly accepted the residual risk of keeping
the exposed heartbeat URL; rotation is no longer a release obligation and was
not performed.

**Recovery Readiness review complete for the approved scope (2026-12-21).**
The owner verified weekly Vultr VPS backups and available Restore actions,
confirmed an independent KeePassXC backup and both current SmartBudget release
archives on Google Drive, and created an encrypted off-site production
configuration archive with matching local and remote read-back SHA-256.
Nine obsolete configuration copies were removed after explicit approval;
seven current files remained. Private feedback attachments rely on weekly
VPS backups; the owner accepted possible loss of newer attachments even if
their database rows survive a newer PostgreSQL restore. Full VPS, attachment
and configuration restore were not performed. No new recovery automation or
destructive restore drill is required for this bounded review.
See [recovery evidence](operations.md#2026-12-21-recovery-readiness-review).
Remaining OPS-001 monitoring and plan-eligibility matters are separate from
the completed recovery-material review.

### Public deployment perimeter (`SEC-012`)

The minimum controls are implemented in repository configuration. FastAPI
allows the configured production hostname and the loopback healthcheck host.
Caddy sanitizes inbound forwarding headers. Production ASGI middleware records
Caddy's exact TCP peer before applying the validated client IP and scheme.
Uvicorn has no published host port. Caddy adds `nosniff`,
`DENY`, a default `strict-origin-when-cross-origin` policy that preserves
capability `no-referrer`, and one-year HSTS scoped to the configured hostname.
Caddy `forward_auth` enforces the shared 3,000-per-60-second cap and nine
per-IP token buckets with separate bounded state. Generic Admin includes the
protected feedback API and release routes outside `/admin`. Application rate
limiting remains mandatory with a single Uvicorn worker.

**2026-12-19: Production Perimeter Review completed with deferred validation.**
The owner verified public HTTPS redirection, public health and response
security headers, Payment Result cache/referrer protection, external rejection
of the internal perimeter endpoint, unpublished application and database
ports, loopback and production Host acceptance, and invalid Host rejection.
The running Uvicorn command uses exactly one worker and disables Uvicorn
proxy-header processing. The configured trusted Caddy address matches its
actual address. The mounted production Caddyfile validated successfully and
matches the repository at `c99b38d`. See the
[public production evidence](operations.md#public-production-perimeter-review-sec-012).

Stage 2 established runtime quota evidence for two download policies, including
spoofed-IP resistance for the application download POST policy. The final
public review did not repeat quota saturation, forwarding-header spoofing,
capability-route/log protection checks or test every policy at runtime. The
mounted configuration confirms the configured policy coverage, not runtime
enforcement or the exact in-memory Caddy configuration. Full application and
perimeter quota validation through public Caddy, including the shared global
cap, remains unverified. See the
[controlled HTTPS evidence](operations.md#controlled-https-deployment-evidence).

`/payment/result` performs one indexed status lookup per syntactically valid
invoice UUID and has no dedicated SEC-007 or SEC-012 quota. The owner agreed
to defer controlled concurrent requests with valid-format unknown invoice IDs
and remaining runtime quota validation as non-blocking for ongoing public
operation. If abuse, elevated latency or database pressure provides a reason
to revisit this work, measure pool pressure, response latency and impact on
other endpoints in a controlled environment. Add rate limiting only if
evidence justifies it and the change is separately approved. No production
configuration change, new payment or load test was performed.

### Public discoverability (`SEO-001`)

**Implemented, deployed and technical production validation completed on 2026-12-20.**

The owner's pre-deployment checks confirmed public availability, document
languages, catalogue and About canonicals, catalogue language links, localized
social metadata, the favicon and 1200 × 630 preview image. Inspected private
pages omitted social previews. Robots and sitemap returned 404, several
public pages lacked discovery metadata or descriptive titles, and inspected
administrative and customer pages lacked explicit noindex directives.

Local web and perimeter regression tests verified the
[implemented policy](current_state.md#current-project-state), including
conditional legal publication, the R17 title amendment, exclusion of request
hosts and private parameters from discovery URLs, and protected responses.
Five opt-in Caddy checks were skipped.

The [public production review](operations.md#2026-12-20-seo-001-deployment-and-public-validation)
verified the following against deployed revision `0aa2421`:

- [x] Robots returned 200 and advertised the absolute sitemap. The sitemap
  returned 200 and contained exactly the 14 expected bilingual canonical
  URLs for seven available content pages; no operational or customer URLs
  were listed.
- [x] Each listed URL returned 200 and declared the expected document
  language, title, description, self-canonical, reciprocal language links,
  and social URL and image. Both approved About titles were verified.
- [x] Representative non-indexable responses returned `X-Robots-Tag: noindex`:
  Admin login and denied Admin access, product checkout, payment result,
  invalid download and booking capabilities, Feedback, product selection,
  refund form and receipt, and API health. Payment and capability responses
  retained cache/referrer protections; Admin and checkout omitted social
  metadata. The sensitive-route cases not separately exercised in production
  retain focused local regression evidence.
- [x] Favicon and the 1200 x 630 Open Graph image were retrieved successfully.
  The owner confirmed the Russian catalogue title, description and branded
  preview image rendered correctly in Telegram Saved Messages.

Technical discoverability is complete for the reviewed scope. Actual search
engine indexing, ranking and rendering on platforms other than the observed
Telegram example are not established by this review. No paid promotion,
search-console integration or new customer transaction was performed.

### Public contact and social-link boundary (`UX-001`)

**D2 approved. Implementation and public production validation complete (2026-12-20).**
The official support path is SmartBudgetSite Feedback plus
`support@neocitrix.com` where applicable. Paid consultation has a separate
commercial entry point. Remove personal Telegram, WhatsApp, Facebook, VK,
LinkedIn and personal email from public support and contact surfaces. Retain
the normal Refund Policy link as appropriate.

G2B locally verified the shared RU/EN footer links to FAQ, Feedback and
`support@neocitrix.com`, the removal of personal contact links, and desktop
and mobile footer navigation.

The 2026-12-20 production review passed 18 read-only page/locale checks
against deployed revision `0aa2421`: catalogue, About, SmartBudget
presentation, Consultations, FAQ, generic Feedback, preselected review
Feedback, seller information and refund policy in RU and EN. All returned
200, preserved locale and offered the six approved footer destinations
(FAQ, Feedback, Leave a review, Contact Support, Legal Information and
Refund Policy). Generic Feedback had no selected topic; review Feedback
preselected the product feedback topic and both language-switch links
preserved it. No inspected page linked to personal social accounts or
unexpected mail addresses. The older desktop/mobile evidence was not
repeated; no form was submitted or purchase initiated.

Cloudflare Email Routing was enabled and the exact
`support@neocitrix.com` forwarding rule was enabled, targeting the owner's
controlled Gmail mailbox. The owner sent one test message from an independent
Yandex mailbox. The message addressed to support was observed in the Gmail
Inbox at 11:01 UTC, confirming inbound delivery through the public channel.
No routing or application configuration changed. UX-001 is complete for
the approved scope; this does not establish a new Feedback ingestion or
refund workflow test.

## 6. Completion Definition

The following were the original release acceptance criteria. The
[2026-12-21 owner-approved final decision](#2026-12-21-final-release-closeout)
records the specific accepted evidence limits for this first release; future
changes must still satisfy their applicable security, financial, correctness
and customer obligations.

The original criteria were:

1. Every item in the Official Release Backlog has reached its accepted end
   state.
2. Every Expected Release Gap has been completed and validated in the release
   environment.
3. The ordinary regression suite and the separate browser regression suite pass
   using the project-configured environment.
4. The complete Alembic chain and model/schema parity have been validated
   against PostgreSQL.
5. Every supported end-to-end customer journey in `operations.md` has been
   completed in the release environment, including its applicable admin
   follow-up.
6. External payment, storage, email, and Calendly behavior required by the
   release has been validated with real provider integrations.
7. Active documentation matches the released behavior, configuration, and
   operational procedures.
8. No unresolved release-critical architecture decision, security boundary, or
   data-recovery blocker remains.
9. A final Release Readiness Review defined in `operations.md` has been
   completed.
10. The [operational readiness gate](#operational-readiness--mandatory-pre-sale-gate)
    has been validated, including monitoring, refund operations, consultation
    capacity, and recovery procedures.
Passing tests alone does not satisfy this definition. Release readiness requires
the architectural, operational, provider, documentation, and end-to-end
conditions to hold together in the intended public environment.
After the final review, the owner authorizes commercial launch. Verify the
access transition and record the UTC cutoff under the
[four-stage rollout](#gate-4--production-deployment-and-live-integration-validation).

### 2026-12-21 Final Release Closeout

**Decision: Release Readiness complete with owner-accepted limitations.
SmartBudgetSite — Public Commercial Release authorized; Operations &
Maintenance begins.** The owner explicitly approved commercial launch and
the accepted limits on 2026-12-21. Record the UTC commercial launch cutoff
as `2026-12-21T15:23:41Z` (the first recorded UTC checkpoint after the
authorization). The owner reported no genuine completed customer sales before
launch. Preserve production validation Sales, pending attempts and all
customer obligations; do not reset the production database. The site had
already opened public HTTPS access for validation on December 4 and the
owner subsequently shared its link. The final read-only public HTTPS health
check returned 200. No ingress, deployment, configuration, migration, payment
or provider mutation was required. The last documented deployed app is
`0aa2421`, Alembic `d24bc8f741e6`; the final public release decision
does not claim a new deployment.

Accepted evidence: all 24 Official Release Backlog items are complete;
Gate 1–3 artifacts and UI/UX acceptance, PostgreSQL migration/parity evidence,
RU/EN and RUB/EUR separate purchase and fulfillment evidence, real product
download and consultation booking/reschedule/cancellation, original-provider
consultation refund, provider webhook delivery, recovery automation and
isolated database restore, public perimeter review, monitoring availability,
technical SEO, public contact channels and synchronized commercial policy
publication. The final review uses the documented full regression/browser
baselines and subsequent focused regression evidence, not a newly repeated
full suite. The Working Queue has no active items. No new release-blocking
defect was found in the bounded final review.

The owner accepted the following residual validation limits for this release.
These are not passed test results or automatic post-launch implementation tasks.

| Area | Accepted limit and operational disposition |
|---|---|
| REL-001 / Lava.top | The provider return may omit invoice identifiers; neutral Payment Result and independent purchase email remain available. Await provider clarification or revisit upon concrete customer impact. Existing paid and pending evidence is retained; no further dedicated test payments, replay or conflict events. |
| R42/R53, G13B/C, G14 and customer support | Product-only full refund, deadline/legacy/alternative cases, receipt/recovery retries, access correction/reissue, expired/interrupted/repeat download support and remaining Feedback/admin journey variations are not all live-verified. Use the existing operator runbooks, focused regression evidence and real requests; no manufactured payment, refund or customer incident. |
| R39/R38 and consultation capacity | Full successor-chain reconstruction, Share expiry/revocation edge cases, guest/meeting platform fallback, capacity saturation/reopening at limit, warning/exhaustion delivery and failure exceptions are not all independently live-verified. Retain existing limits, manual suspension and operator procedures; observe applicable genuine events. |
| G13D / REL-002 / OPS-001 monitoring | Existing scheduled jobs, heartbeats, transport checks, resource review and public availability are retained. Actual business-event delivery/fallback, retries, missed-heartbeat and catch-up cases, provider replay, 30-minute detection SLO, actual ACME renewal, continuous resource/DB/5xx coverage and monitoring plan eligibility are not all established. No artificial outage, new collector or paid monitoring-only initiative; investigate observed failures and validate relevant plan terms when needed. |
| OPS-001 recovery | Verified database restore and off-site retention, configuration archive read-back, weekly VPS backups, independently available KeePassXC backup and product archives. Full VPS/config/attachment restore not rehearsed; weekly Feedback attachment loss exposure accepted. Refresh configuration archive upon material changes. |
| SEC-012 and product validation | Full production quota saturation, spoofing/load/perimeter edge cases and every Excel bitness/platform combination were not repeated or independently reproduced. Retain mandatory controls, prior regression evidence and approved compatibility disclosures. |
| Commercial terms and financial operations | Public policy and disclosures verified; explicit D6/R54 workbook EULA wording deferred until the next planned SmartBudget release. Payout compatibility (including Solo Bank) unverified and deferred until actual revenue is available. Product Refund Rate uses existing PostgreSQL data when sales exist; no dashboard, new paid test or payout was authorized. |

The initial owner-approved MVP legal and market-risk assessment remains
accepted; this review is not independent legal certification. Mandatory
customer rights, timely support, payment and refund correctness, administrative
security, privacy, backups and recovery remain operating obligations. An
observed material failure, provider change, new requirement or concrete
customer risk can trigger a bounded maintenance task. Accepted limits do not
establish provider or legal facts without evidence and do not create an
automatic website backlog.

**Commercial launch and analytics:** use the recorded cutoff
`2026-12-21T15:23:41Z` and the
[refund analytics rule](architecture/commerce_and_delivery.md#refund-scope-and-analytics).
Include genuine product sales with authoritative payment confirmation at or
after cutoff; exclude identified validation transactions and consultation-only
refunds. No real payout is required until actual revenue is available.

The review is complete for the approved scope. Repository documentation
closeout remains subject to the normal user-reviewed commit and push workflow.

## 7. Maintenance Philosophy

After the first public release, SmartBudgetSite enters operations and
maintenance:

- SmartBudgetSite changes should normally be small, focused, and independently
  reviewable;
- local improvements should be preferred over broad architectural rewrites;
- the existing route, service, repository, entitlement, and provider boundaries
  should be extended rather than replaced without an approved architecture
  decision;
- security updates, dependency maintenance, provider compatibility, recovery
  validation, and critical customer journeys remain ongoing responsibilities;
- consolidate related changes and checks around observed operational evidence
  or a concrete product need. Keep work bounded to protect the owner's time.
  Use temporary deployment configurations only for a concrete risk. Accepted
  noncritical limitations carry no automatic development obligation;
- the main product-development focus should return to SmartBudget Excel and its
  forecasting-first financial decision-support value.

Maintenance mode does not mean that SmartBudgetSite becomes static or
unimportant. It means that the site provides stable product infrastructure while
receiving bounded security, operational, compatibility, and customer-workflow
improvements.
