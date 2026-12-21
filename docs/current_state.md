# Current State

## Purpose

This document is the authoritative snapshot of current implementation state,
external constraints, deferred work, and immediate priorities. Architectural
rules belong in the documents under `docs/architecture/`; chronological details
belong in `docs/history/sprint_checkpoints.md`.

## Current project state

**Public Commercial Release — authorized 2026-12-21. Operations & Maintenance.**
The owner approved the final readiness review with explicitly accepted residual
validation limits. The recorded commercial launch cutoff is
`2026-12-21T15:23:41Z` (owner authorization checkpoint). The site was already
publicly accessible, and the final public HTTPS health check returned 200; no
deployment, configuration change or new payment was required. The latest
documented application deployment is `0aa2421` (2026-12-20), Alembic
`d24bc8f741e6`. All 24 Official Release Backlog items are completed.
Working Queue is empty. The owner reported no genuine completed customer sales
before launch; preserve the production test records and ordinary customer
obligations.

The [final release decision](release_readiness.md#2026-12-21-final-release-closeout)
governs the disposition of earlier planned validation checks and supersedes
pre-launch status wording retained in the detailed checkpoints and mapping
below. No open development sprint or automatic post-release website backlog
is authorized. Keep the existing business, security, recovery and customer
support rules in force. Respond to demonstrated operational, security,
customer-support or commercial needs, with SmartBudget Excel as the primary
development focus.

Operational:

- Admin Dashboard
- Products admin
- Product Releases admin foundation and upload flow
- Feedback admin
- Consultation Entitlements admin
- Sales admin
- admin filtering and pagination
- protected consultation booking page
- protected product download page

Commerce and delivery:

- `Sale` is the order header and `SaleItem` is the purchased-item snapshot.
- New product sale items are fixed to the active `ProductRelease` during payment
  preparation.
- Product release archives are uploaded through the admin flow to private
  Cloudflare R2 storage.
- Release archives have an inclusive application-level limit of 50 MiB. Size
  and SHA-256 metadata are calculated in bounded 1 MiB chunks without buffering
  the complete archive in route memory; larger archives receive HTTP 413 before
  R2 upload or `ProductRelease` persistence.
- `REL-004` is complete. Release upload now uses unique opaque R2 keys, verifies
  object metadata before persistence, treats identical retries idempotently,
  rejects conflicting retries without storage changes, and compensates only
  after a fresh ownership check proves an attempt object is unowned.
- Uncertain ownership or cleanup failure returns an opaque operation reference
  and retains the object for founder-operated reconciliation. The reconciliation
  command is read-only by default and its explicit delete mode is age-gated,
  current-key-only, and protected by an immediate database ownership recheck.
- `REL-005` is complete. The administrative Publish control delegates to a
  service-owned transaction that locks the owning product row, verifies the
  persisted R2 object's size and SHA-256, deactivates the previous release, and
  activates the selected release. Re-publishing the active release safely
  re-verifies storage and preserves its original release timestamp.
- The normal administrative release path has now been validated against live
  Cloudflare R2 for `smartbudget-int-standard`: the test artifact
  `SmartBudget_UserGuide.zip` was persisted as `ProductRelease` version `0.1`,
  published, and shown as active/current with a release timestamp and
  `cloudflare_r2` storage. This is integration-validation evidence only; the
  artifact and version are not the final commercial SmartBudget release.
- `DownloadEntitlement` provides backend-controlled, tokenized access with a
  configurable expiry and retry limit.
- Payment preparation is provider-independent and creates pending records. The
  first bounded Lava.top checkout slice now adds provider-independent
  `PaymentProviderOffer` mappings, resolves the product/provider offer, calls
  the hosted invoice API, persists the returned invoice ID on the still-pending
  `Sale`, and returns the hosted payment URL. Provider failures preserve and
  mark the sale failed without creating entitlements.
- Lava.top Price-by-request mappings may share one external Offer ID across
  multiple internal SmartBudget products while remaining explicit per-product
  mappings. SmartBudgetSite remains authoritative for SKU identity, catalog
  currency and amount, Sale/SaleItem snapshots, releases, entitlements, and
  fulfillment. Provider offer identity is not sufficient by itself for payment
  fulfillment or reconciliation.
- The protected product Admin edit page now shows the Product's Lava.top mapping
  or a clear unconfigured state and supports creating or updating the external
  Offer ID through a service-owned transaction. It also reports informational
  checkout readiness and names any missing `in_sale` status, active price,
  active release, or Lava.top mapping prerequisite. Mapping changes do not call
  Lava.top, validate an Offer ID remotely, or mutate Product lifecycle state;
  the CLI mapping script remains available as fallback tooling.
- A manual live Lava.top smoke run through the existing SmartBudgetSite services
  validated the path from the current EUR catalog price and active
  `ProductRelease` through pending `Sale`/`SaleItem` preparation,
  `PaymentProviderOffer` resolution, real invoice creation, and persistence of
  the provider invoice ID in `Sale.external_payment_id`. The sale remained
  `pending`, and the hosted payment URL was deliberately not printed. This
  validates invoice creation, not payment confirmation or fulfillment; the
  current catalog amount is not asserted as final commercial pricing.
- Public product checkout now requires an explicit currency query parameter and
  resolves the active catalog price strictly by exact product slug and currency;
  buy-page links carry the currency of their displayed catalog price.
- Public checkout POST initiation now re-resolves the exact product, normalized
  currency, active catalog price, active release, provider offer, and optional
  consultation add-on server-side. Product and service snapshots are persisted
  as separate `SaleItem` rows, the `Sale` total is derived from those snapshots,
  and successful Lava.top invoice creation returns an HTTP 303 redirect to the
  hosted checkout URL.
- Lava.top invoice creation now includes localized browser return URLs from
  the server-owned `PUBLIC_BASE_URL` wherever an HTTPS base is configured.
  `/payment/result` reads the stored payment and purchase email delivery states
  by exact Lava.top invoice ID and renders localized outcomes. Initiation and capacity errors retain
  their existing presentation. Browser results are read-only and protected
  against caching and referrer disclosure.
- WQ-009 presentation remediation is implemented locally. The December 13
  production review verified direct lookup for an existing paid invoice. The
  observed Lava.top return supplied only `lang=ru`. Parameter propagation and
  its cause remain open under REL-001.
- Authoritative Lava.top payment confirmation is implemented through a
  dedicated inbound `X-Api-Key` webhook for `payment.success` and
  `payment.failed`, plus an explicit server-to-server invoice lookup/manual
  reconciliation command. Both normalize provider data and reuse the same
  locked Sale reconciliation path keyed by provider invoice identity.
- A successful result now atomically changes a pending Sale to paid and creates
  one exact-release download entitlement per product item plus one consultation
  entitlement per consultation service item. Failed results change pending to
  failed without fulfillment. Same-result replay is idempotent; terminal
  conflicts and reconciliation mismatches do not rewrite history.
- WQ-014 Sales Admin defaults to paid and refunded records. Explicit filters show all
  records, individual payment states, or Sales with payment evidence to review.
  Recent and older ordinary pending attempts have neutral labels. Recorded
  manual or individual non-terminal observations and actionable payment
  exceptions are shown separately. Age does not trigger a review warning.
- Purchase access recovery uses a full-width, four-row Reason field
  and a wider corrected email field. Its verification and recovery workflow
  continue to apply.
- Local Sales Admin validation passed 33 focused tests, 1,533 ordinary tests
  with 22 skips, and four Chromium cases at 390 and 1280 pixels. Browser
  coverage verified Sales filters, form dimensions and recovery preparation.
- Sales Admin now provides a founder-operated, full-refund-only workflow. One
  provider-independent `RefundOperation` snapshots the paid Sale amount,
  currency, provider, and external payment identity in `pending`; a database
  uniqueness invariant prevents a second operation for the Sale. SmartBudgetSite
  does not call a Lava.top refund API. After the founder manually completes and
  verifies the exact refund in Lava.top Sales, a second explicit acknowledgement
  atomically confirms the operation, changes the Sale to `refunded`, cancels
  available product/consultation entitlements, and preserves completed, booked,
  expired, cancelled, provider-event, and attempt history. Protected download
  and booking validation also fails closed unless the owning Sale remains paid.
- A real 50 RUB hosted Lava.top payment succeeded provider-side. On 2026-08-10,
  Sale #6 was manually reconciled through the server-to-server invoice lookup:
  authoritative confirmation changed it from pending to paid and created
  exactly one `DownloadEntitlement` for its product `SaleItem`. It created no
  `ConsultationEntitlement` because the Sale contained no consultation item.
  Repeating the same reconciliation returned idempotent and did not duplicate
  fulfillment.
- The earlier 50 RUB Sale #5 remains pending because Lava.top reported its
  invoice as non-terminal (`NEW`/`IN_PROGRESS` equivalent). No payment status
  was forced manually for that Sale.
- On 2026-08-11, real Sale #7 was confirmed through the explicit authoritative
  server-to-server reconciliation path. Its purchase email was sent through
  Resend, the protected product access page opened, and the protected download
  completed successfully. This validates the manually reconciled product-only
  delivery journey, not automatic Lava.top webhook delivery.
- On 2026-08-14, real Sale #8 validated a 100 RUB bundle payment (50 RUB
  product plus 50 RUB consultation). Lava.top reported the invoice as
  `COMPLETED`; manual reconciliation changed the Sale to paid and made exactly
  one product entitlement and one consultation entitlement available. The
  purchase email was sent and both protected access pages opened. The founder
  then issued the full 100 RUB refund manually; Lava.top showed `SENT` and a
  refund date, and explicit SmartBudgetSite confirmation changed Sale #8 to
  refunded. Both old product and consultation capabilities were denied after
  refund. The money was later returned to the customer's bank card while
  Lava.top continued to display `SENT`; no later provider UI state was observed.
  `SENT` is provider refund evidence, not proof of final bank/card settlement.
  This did not validate live webhook delivery or a browser return from Lava.top.
- Live automatic webhook delivery/resend and end-to-end RUB/EUR payment and
  payout validation remain incomplete. Live Lava.top webhook delivery cannot be
  validated until SmartBudgetSite has a public HTTPS deployment or approved
  temporary public endpoint.
- Lava.top is the approved first production payment provider within the
  provider-independent architecture. Stripe remains the strategic long-term
  target after legitimate long-term Stripe infrastructure becomes available;
  it is not the next MVP implementation target.
- A real Lava.top creator account and SmartBudget creator profile now exist at
  the public slug `smartbudget`. `contact@neocitrix.com` is the Lava.top account
  contact, while `support@neocitrix.com` is the public customer-support address.
  The account UI confirms support for digital products, configurable pricing
  options including price by request through API, a payment-widget configuration
  flow, and provider-hosted file attachments. These observations remain
  account/UI evidence only; they are distinct from the separately confirmed
  invoice API contract and do not establish complete payment workflows or
  production validation.
- The Lava.top invoice contract is now confirmed: `POST /api/v3/invoice` uses
  server-owned `X-Api-Key` authentication and the `email`, `offerId`, `currency`,
  and `amount` fields; the response invoice `id` is the external payment identity
  and `paymentUrl` is the hosted checkout destination. RUB, USD, and EUR are
  supported for this flow, and the observed RUB minimum is 50 RUB. The provider
  Product ID and Offer ID are distinct; invoice creation uses the Offer ID.
- End-to-end production behavior remains unvalidated, and Lava.top attachments
  are intentionally not the SmartBudget delivery path; SmartBudgetSite-owned
  entitlements, protected access, purchase emails, and private R2 delivery
  remain required.
- Payment-success orchestration creates item-owned entitlements atomically.
  The same authoritative transaction creates exactly one
  `PurchaseEmailDelivery` per Sale, then commits before any email transport.
  Post-commit orchestration renders one product, consultation, or bundle email
  with SmartBudgetSite-protected access and sends it through the
  provider-independent transport boundary backed by Resend.
- WQ-019 was deployed on 2026-12-13 and standardizes the download and booking
  buttons across all six purchase email templates. Standalone buttons follow a
  separate bold heading, and historical bundles retain their numbered sections. Local renderer and
  delivery tests passed, including full protected URLs in plain text. Live email
  client rendering after this change remains unverified.
- The purchase email signature has been standardized locally across all six
  variants. HTML uses a thin separator and a bold team name on the second
  line. Plain text keeps the two lines and a text separator.
- Purchase-email states are `pending`, `sending`, `sent`, `failed`, and
  `reconciliation_required`. Claiming commits `sending`, attempt count, and
  attempt time before the external call. Normal Admin retry covers pending,
  failed, and ambiguous sending attempts younger than 23 hours using the stable
  `purchase-email/{delivery_id}` Resend idempotency key. A separate persisted
  sending-start timestamp prevents later retries from extending that window.
  Older ambiguous sends are lazily persisted as reconciliation-required and
  cannot use normal retry;
  a separate protected action requires the operator to confirm in Resend that
  the message was not sent before authorizing another attempt.
- Purchase-email delivery is disabled unless explicitly enabled. Enabled
  configuration requires the Resend key, sender identity, and server-owned
  public base URL. Automated coverage uses fake transports. Sales #7 and #8
  confirm live product-only and bundle Resend delivery plus protected access;
  provider click-tracking behavior for capability links and the remaining
  customer journeys remain unvalidated.
- Hosted Lava.top checkout and the browser return have local regression
  coverage. Confirmed payment, entitlements, customer access, and purchase
  emails remain controlled by authoritative webhook and server-to-server
  reconciliation workflows.
- The catalog-defined selected price determines currency: RUB for Russian
  customers and EUR for international customers. Payout routing remains
  operational rather than application business logic. The planned foreign EUR
  destination is Solo Bank, whose compatibility still requires production
  validation.

Consultations:

- Add-on and standalone consultation offers are distinguished by `usage_type`.
- Protected founder-operated Consultation Offers Admin now lists, creates, and
  maintains consultation `ServiceAddon` catalog records separately from
  purchased entitlements. New records use server-generated UUID technical
  codes; routing identity fields are immutable after creation; deactivation is
  the removal mechanism and no physical delete path is exposed.
- Active consultation-offer identity and resolution include `family_slug`,
  `package_code`, `service_type`, `usage_type`, and `currency_code`. Creating or
  activating a version atomically deactivates the other active offer with the
  same full identity, while different currencies and usage types remain
  independent. Product-plus-consultation checkout selects the offer in the
  exact product currency.
- Consultation ownership is represented by a backend-owned
  `ConsultationEntitlement` tied to a service `SaleItem`.
- Elapsed available consultation entitlements are lazily reconciled to the
  persisted `expired` status when Consultation Entitlements Admin is opened,
  before filtering and pagination. Booked and cancelled history is preserved;
  MVP requires no scheduler or background expiration worker.
- Consultation Entitlements Admin continues to manage purchased booking rights,
  not catalog offers.
- `CODE-003` is complete: consultation entitlement creation requires a
  consultation service item owned by a `PaymentStatus.PAID` sale.
- The protected booking page validates the entitlement before exposing the
  localized booking action. R39-A provisions an individual Share through a
  CSRF-protected POST, persists it against the entitlement and reuses it on
  repeat access.
- WQ-025 is implemented locally. Purchase email booking links carry the saved
  purchase language. Booking access shows a localized status and an expiry
  with a timezone, including a UTC fallback.
- WQ-020 was deployed on 2026-12-13. Creation, recovery, and response validation
  use the exact Share name `SmartBudget Consultation:<provisioning_reference>`.
  The booking POST saves the verified Share URI and URL before redirecting and
  reuses existing stored Shares. Migration `d24bc8f741e6` removes the obsolete
  confirmation column. Mocked Calendly regressions and isolated PostgreSQL
  migration checks passed. Live creation with the new Share name remains open.
- WQ-024 Share provisioning monitoring was deployed on 2026-12-13. The booking
  service records one actionable incident per unresolved eligible entitlement
  failure and resolves it after verified success. The existing Alert Dispatcher
  handles notifications. Focused tests passed, including isolated PostgreSQL
  checks for concurrent failures, rollback durability, and stale attempts.
  Production infrastructure and empty-queue scanner/dispatcher checks passed.
  Live incident creation, recovery and alert delivery remain unverified.
  [Investigation procedure](operations.md#calendly-share-provisioning-incidents)
- Booking lifecycle, normalized webhook handling, real HMAC verification,
  reconciliation orchestration, replay-safe transitions, and admin visibility
  are implemented.
- Calendly webhook signatures enforce a symmetric, inclusive 180-second
  timestamp tolerance at the HTTP transport boundary. This is separate from the
  idempotent consultation lifecycle transitions applied after verification.
- `CONS-001` is complete: the Calendly webhook HTTP route owns the successful
  request transaction, commits only after webhook processing succeeds, and
  returns HTTP 204 only after the commit completes. Lower-level consultation
  lifecycle services continue to flush without owning the commit.
- WQ-022 was deployed on 2026-12-13. Verified final Calendly cancellations queue
  one administrator email per Invitee and recipient identity in the webhook
  transaction. The existing Alert Dispatcher sends it through Resend, and
  reschedule-linked cancellations are ignored. The production dispatcher pass
  completed on an empty queue. Subscription event coverage and live delivery
  remain unverified. See the
  [architecture](architecture/consultations.md#final-cancellation-notifications)
  and [operating procedure](operations.md#final-calendly-cancellation-emails).
- Manual Calendly booking, Google Meet, email, cancellation, Google Calendar,
  API, and PAT validation are complete.
- R39-A implements signed Share correlation, provider Event and Invitee
  verification, atomic first-booking reconciliation and verified rescheduling.
  A verified booking created within its entitlement window can reconcile even
  if lazy expiration already ran. Production Calendly subscription creation
  was recorded on 2026-11-29. R39-B implements scheduled expiry revocation with
  durable retry state and operator visibility. Live scheduler validation remains
  open.
  R39-C implements permanent booking access closure, early Share revocation,
  and founder-verified meeting disposition with the audited refund exception.
  See the production evidence for
  [booking and rescheduling](#production-consultation-booking-and-rescheduling)
  and [meeting disposition](#consultation-disposition-checkpoint---2026-12-05).

Feedback:

- Feedback administration is consolidated behind protected admin routes.
- `SEC-003`, `CODE-002`, and `CODE-001` are complete. A zero-purchase response
  from `POST /v1/check-purchase` remains exactly `{"verified": false}`. A
  qualifying email receives only opaque `purchase_reference` values plus public
  product name and edition; internal sale, sale-item, product, payment, and
  provider identifiers remain backend-only.
- One paid product purchase is selected automatically without displaying a
  selector. Multiple paid product purchases display a product selector. False,
  malformed, and request-error responses fail closed.
- Product-feedback submission sends the normalized email and opaque
  `purchase_reference`. The service resolves the reference only against paid
  product `SaleItem` ownership for that email, rejects forged or cross-email
  references, and persists the verified `product_id` on the feedback record.
  Email remains a practical lookup key, not proof of identity or mailbox
  ownership.
- The current implementation still publishes approved product feedback from
  `feedback_messages` via `is_published`.
- Public review navigation now renders a localized semantic HTML page at
  `/reviews/{slug}`, with complete empty and populated states. A service-level
  public projection limits template data to approved review content and excludes
  customer, purchase, support, moderation, and administrative metadata.
- The intended separation into private feedback and distinct curated public
  review/Q&A entities remains future work.
- Workstream A introduced `purchase_issue`, `download_issue`, and
  `purchase_support` as private, urgent topics with required contact email and
  optional purchase reference. A typed `PAY-*` from the existing Sale reference
  contract is stored in `FeedbackMessage.support_reference` without lookup.
  The selected topic and typed reference are customer-supplied context.
- The localized **Report a download problem** links preselect `download_issue`.
  A resolved `DL-*` displays the readonly support reference and authoritative
  Sale email, safe purchase context, and editable subject and message. Submission
  is explicit. The alternate-contact route and invalid, unknown, or unsupported
  URL references leave the customer in ordinary Feedback without purchase
  context. See the [download support
  flow](architecture/feedback.md#download-support-flow-prefill).
- `ARCH-003` and `ARCH-001` are complete. The Feedback HTTP route now translates
  the multipart request and delegates the full submission workflow to the
  feedback application service.
- The feedback submission service is the explicit transaction owner.
  The service commits Feedback, attachment rows and required alert obligations
  after writing accepted files. Validation, persistence, file-write or commit
  failure rolls back the transaction and removes files written by the submission.
- Urgent alerts for new purchase/download issues are implemented under
  migration `d70fa8bc2194` and deployed to production on 2026-12-06. The
  dedicated outbox and updated once-per-minute Alert Dispatcher are active.
  Scheduled runtime and empty-queue handling passed; real Telegram/SMTP
  Feedback delivery remains unverified because no production test Feedback
  was created and no real notification was sent. See [urgent operator
  alerts](architecture/feedback.md#urgent-operator-alerts).
- `SEC-011` is complete. Feedback attachments use private local storage under
  `UPLOAD_DIR/feedback` and persist only validated relative
  `feedback/<random-name>.<extension>` keys. Submissions allow at most five
  files, 20 MiB per file, and 25 MiB combined.
- Attachments share their owning feedback record's retained lifetime and are
  downloadable only through the protected admin feedback detail workflow.
  Cleanup failures are logged without customer content and without replacing
  the original submission error.
- The founder-operated reconciliation command reports missing files, orphan
  files, and unsafe keys without mutation by default. Its explicit deletion mode
  removes only validated generated orphan files below the feedback root.
- `A11Y-002` is complete. Submission, purchase-verification, and attachment
  changes use distinct localized live regions: progress and success are polite,
  while failures are assertive. Purchase errors are associated with the email
  control, the multiple-purchase selector is exposed as required, and hidden or
  corrected controls clear obsolete required, invalid, and error associations.
  Single-purchase verification no longer moves focus; an Enter-triggered
  multiple-purchase check moves focus once to the required selector.

Infrastructure and quality:

- `SEC-007` is complete at the application boundary. Abuse-sensitive feedback,
  purchase lookup, public checkout initiation, download, consultation,
  admin-authentication, and Calendly webhook requests use a thread-safe
  process-local rolling-window limiter with bounded HMAC identities,
  deterministic 429/`Retry-After` behavior, localized browser handling,
  privacy-safe coalesced logs, and fail-closed capacity behavior. Checkout
  initiation uses an IP-based limit of 8 attempts per 10 minutes before any
  catalog, sale, release, provider-offer, or Lava.top work.
- Initial production requires one application worker and application rate
  limiting. Counter reset on restart is an accepted residual risk. Multi-worker
  production remains unsupported until a shared atomic backend is approved.
- `SEC-012` is implemented in repository configuration. Production FastAPI
  accepts `SMARTBUDGET_HOST` and the loopback healthcheck host. Caddy adds
  the HTTPS security headers and host-scoped one-year HSTS, preserving
  capability `no-referrer`. Uvicorn has no published port and delegates
  forwarding-header handling to ASGI middleware that verifies Caddy's exact
  TCP peer. Caddy sanitizes inbound forwarding headers. Its `forward_auth`
  applies a shared 3,000-per-60-second cap and nine independent per-IP token
  buckets with bounded state separate from application quotas. Generic Admin
  covers the protected feedback API and release routes outside `/admin`.
  Stage 2 verified the controlled production perimeter, including the
  application and perimeter download quotas exercised in the
  [production evidence](operations.md#controlled-https-deployment-evidence).
  Perimeter validation for public exposure remains open.
- `DOC-002` and `DOC-003` are complete, closing the Official Release Backlog.
  The port contract now distinguishes fallback, local, production-internal,
  Docker host/container, frontend-origin, and external-provider ports while
  preserving environment precedence. Active Calendly documentation reflects
  the confirmed request-level durable webhook commit and separately retains
  real-provider reconciliation as release-environment validation.
- `SEC-009` is complete. Download and consultation booking capability responses
  use private no-store cache headers and `Referrer-Policy: no-referrer`,
  including handled errors, unsupported methods, and the signed-R2 redirect.
  Uvicorn access records omit query strings and redact literal or percent-encoded
  capability paths while retaining ordinary request diagnostics. SQLAlchemy
  hides bound parameters globally, signed R2 responses override cache behavior,
  and the development consultation helper reveals the full capability only
  through an explicit sensitive-output flag.
- Production reverse-proxy access-log suppression, CDN cache bypass, and
  provider telemetry behavior remain release-environment validation obligations;
  no proxy technology or deployment configuration was introduced by `SEC-009`.
- The existing Vultr VPS in Amsterdam remains dedicated to VPN
  connectivity and is separate from the SmartBudgetSite production host.
- The production VPS was provisioned on 2026-11-12. The owner subsequently
  verified private FastAPI and PostgreSQL 16 deployment, migrations, and
  internal health. The
  [VPS runbook](operations.md#production-vps-provisioning-2026-11-12) records
  provisioning evidence. The
  [current deployment stage](#3-production-deployment-and-live-validation)
  records the latest deployment status and remaining verification.
- The production PostgreSQL backup service and persistent 03:00 UTC timer
  were installed and validated. The manual systemd run on 2026-11-24 and
  scheduled runs from 2026-11-25 through 2026-11-28 succeeded. The 2026-11-28
  pre-deployment backup exercised local pruning. The owner independently
  confirmed local and encrypted off-site inventories, verified SHA-256, and
  restored a 2026-11-24 automated archive into an isolated PostgreSQL
  database with 29 tables and Alembic revision `9f3b1a7c2d84`. On 2026-11-26,
  the owner rebuilt Windows rclone access with fresh authorization from
  KeePassXC records and independently retrieved and verified an off-site
  archive. Prior local tests covered failure isolation, retention, PostgreSQL
  16 archive validation, Linux locking and rclone encryption on a local
  filesystem. OPS-001 remains open. See the
  [production evidence, recovery procedure and remaining checks](operations.md#automated-postgresql-backup-and-retention-ops-001).
- The 2026-12-21 Recovery Readiness review verified two weekly Vultr VPS
  backup entries (December 7 and 14), enabled scheduling and the visible
  Restore action. The owner confirmed an independently accessible KeePassXC
  backup and both current release archives on Google Drive. A separate
  encrypted production configuration archive on Google Drive was uploaded
  and read-back SHA-256 verified; nine explicitly approved obsolete config
  copies were removed, leaving seven current files. The owner accepted
  weekly VPS backup protection for private feedback attachments, including
  possible loss of attachments created since the last usable backup.
  No full VPS or configuration restore was attempted. Recovery Readiness
  is complete for the approved scope; outstanding monitoring limitations
  remain separate from this review. See
  [recovery evidence](operations.md#2026-12-21-recovery-readiness-review).
- Better Stack is the approved external heartbeat provider as of 2026-11-26.
  The owner verified the production backup heartbeat after a manual
  systemd run, test email delivery, and missed-heartbeat detection and
  recovery with a temporary monitor. The [2026-12-19 backup review](operations.md#2026-12-19-backup-and-recovery-review)
  verified six subsequent daily runs, seven local and fifteen encrypted off-site
  archives, pruning and heartbeat availability. Catch-up, production backup
  failure monitoring and commercial plan eligibility remain open. The owner
  accepted the residual risk of retaining the existing heartbeat URL; rotation
  was not performed. See the [monitoring runbook](operations.md#systemd-installation-and-monitoring).
- The Windows workstation uses Hiddify with XRay/VLESS Reality as the primary
  censorship-resistant connection and AmneziaVPN with AmneziaWG2 as the
  fallback. The XRay server configuration was independently validated through
  Hiddify; the XRay mode of the AmneziaVPN Windows client is not used because
  its TUN/tun2socks path produced incomplete browser traffic. Russian and
  international sites, ChatGPT voice mode, and localhost access were manually
  validated through Hiddify.
- Cloudflare Registrar ownership and DNS operation for `neocitrix.com` are
  verified. Public commercial activation remains pending.
- Cloudflare R2 integration is implemented, and the normal live administrative
  upload, `ProductRelease` persistence, and publication path has been validated
  with a test artifact. Final commercial-release validation and live
  failure/retry/reconciliation exercises remain separate release-environment
  work.
- A separate Playwright/Chromium browser regression layer protects critical
  client-side behavior without changing ordinary pytest discovery. Playwright
  remains a development/test-only dependency.
- Structured webhook audit fields preserve provider, event type, and processing
  status in operational console log output without changing ordinary log output.
- Localized public HTML documents declare the resolved English or Russian
  language, while the currently English administrative interface declares
  English independently of the selected public UI locale.
- The shared HTML template uses the approved SmartBudget SVG, ICO, and PNG
  icons, including the Apple Touch Icon. The conventional `/favicon.ico`
  serves the bundled ICO. Public content templates opt into localized Open
  Graph and Twitter/X previews using a shared English 1200 × 630 image and
  absolute URLs from `PUBLIC_BASE_URL`. Share URLs carry only the resolved
  language. Customer-specific and administrative pages omit social metadata.
  See [SEO-001](release_readiness.md#public-discoverability-seo-001) for
  production validation evidence.
- SEO-001 was deployed and validated in production on 2026-12-20. `/robots.txt` allows crawling
  and advertises `/sitemap.xml`. Both support GET and HEAD. The sitemap and
  HTML canonical and reciprocal EN/RU links use only `PUBLIC_BASE_URL`, an
  approved path and the locale. The English catalogue uses `/`, Russian uses
  `/?lang=ru`, and other pages use explicit `?lang=en` or `?lang=ru`. The
  `/products` redirect and query/cookie language resolution are unchanged.
  Without a configured base, robots omits the sitemap, the sitemap returns
  503 and HTML omits absolute discovery and social links.
- Indexable pages are the catalogue, `/products/smartbudget` while listed,
  `/about`, `/consultations`, `/faq`, and the available
  `/legal/seller-information` and `/legal/refund-policy` pages. Each has a
  localized title and a standard description from its approved social copy.
  Legal pages follow the same seller configuration and policy publication
  checks as their routes. With both published, the sitemap has 14 URLs.
- Other application routes receive `X-Robots-Tag: noindex`, including Admin
  and product release management, both checkouts, payment results, downloads,
  booking, refund forms and receipts, Feedback, product selection, Reviews
  and APIs. Static assets, favicon, discovery files and the legacy catalogue
  redirect are exempt. Existing social previews remain available for product
  selection, Reviews and Feedback without a support reference. Access control,
  cache and referrer protections remain independent of indexing.
- Local verification used the project virtual environment and external pytest
  paths. Web, rate limiting and perimeter tests passed 618 cases. A final
  metadata, language, navigation and perimeter run including the unlisted
  product case passed 121. Both runs skipped five opt-in Caddy checks.
  Production checks passed for all 14 sitemap URLs and representative
  non-indexable routes, including an unauthenticated Admin denial and the
  product checkout form. The owner verified the localized catalogue preview
  in Telegram. Actual crawler indexing and other social-platform rendering
  were not independently verified. See the
  [SEO-001 production evidence](operations.md#2026-12-20-seo-001-deployment-and-public-validation).
- `DB-001` is complete. A clean PostgreSQL database migrated through the full
  Alembic chain to `2f6a9d7c4e10`; the three consultation entitlement
  timestamps use `timestamp with time zone`, the existing active-price partial
  unique index matches SQLAlchemy metadata, and `alembic check` reported no new
  upgrade operations. The `PaymentProviderOffer` foundation migration was
  subsequently upgraded, downgraded, and re-upgraded against PostgreSQL at
  revision `7b91c5e2a4f0`, where `alembic check` again reported no new
  operations. Revision `3e91b7c2a6d4` removes only the provider/external Offer
  ID uniqueness constraint for shared Price-by-request mappings and has been
  applied successfully to the configured PostgreSQL development database. Its
  downgrade remains separate environment validation.
- The latest full ordinary suite recorded 1,492 passes and 20 skips. See the
  [Feedback workspace closeout](#feedback-purchase-and-download-support-workspace-closeout).
  The earlier founder-operated full-refund implementation recorded 615 passes
  in the full ordinary suite. The focused refund service,
  Admin, locking, capability-boundary, and schema-parity suite passes 54 tests. The
  earlier PaymentProviderOffer Admin and checkout-readiness focused suite
  remains at 62 tests. The focused `REL-004` upload, storage,
  logging, repository, reconciliation, route, and download suite passes 77
  tests. The focused SEC-009 capability, logging, SQL, storage, helper-script,
  and support-isolation suite passes 50 tests. The focused Feedback
  rendered-contract and API suites pass 33 tests, and the browser suite passes
  15 tests. The focused Lava.top checkout, provider-offer repository, client,
  and configuration suite passes 38 tests. The public checkout initiation and
  result-page regression suite passes 13 tests; the focused checkout and
  SEC-007 rate-limit run passes 40 tests. The focused public review route and
  repository suite passes 9
  tests. The focused Calendly webhook route suite remains at 8 passing tests,
  including request-level durability validation through a fresh independent
  SQLAlchemy session.

## Approved SmartBudget 1.0 commercial position

On 2026-10-26, the project owner approved launch pricing and perpetual use of
the purchased SmartBudget 1.0 release: one-time purchase, no subscription,
including budgeting for future years. Consultation remains an optional paid
service. The authoritative launch price table is in
`architecture/commerce_and_delivery.md`, with consultation pricing and sales
modes in `architecture/consultations.md`; durable positioning is in
`product_positioning.md`.

These are the intended release catalog/UI values, not a claim that the database,
Lava.top mappings/offers, or public website have been updated. Applying them is
separate execution work. D6 settles the update and support terms. The 2026-12-21 review confirmed website terms and recorded the owner-approved
non-blocking EULA wording deferral until the next planned product release.

## Commercial launch and operating boundary

The 2026-11-13 [first-release sales model amendment](architecture/commerce_and_delivery.md#first-release-sales-model-amendment)
approves separate SmartBudget and standalone consultation purchases. The
default-off `BUNDLE_CHECKOUT_ENABLED` flag suppresses public RU/EN bundle
offers and rejects direct bundle initiation. Existing bundle transactions
continue through their original processing. Retain the separate production
database, including historical pre-launch test Sales, without resetting it.
The Product Refund Rate cutoff is `2026-12-21T15:23:41Z`; use authoritative
paid product Sales and confirmed refunds under the
[analytics rule](architecture/commerce_and_delivery.md#refund-scope-and-analytics).
No separate analytics feature is authorized; calculate from PostgreSQL when
commercial sales exist and exclude identified test Sales.

RUB and EUR payments and primary fulfillment are evidenced by the prior
production purchases; the owner deferred payout validation until revenue is
available. Solo Bank compatibility is not established. The Lava.top browser
return identifier issue remains an external dependency, with neutral result
guidance and purchase email delivery as the existing customer path.
The [final release decision](release_readiness.md#2026-12-21-final-release-closeout)
records the remaining accepted evidence limits and their operational handling.

## Pre-release sequence and validation history

The following checkpoints preserve the release preparation evidence. They are
not an active development queue. The final closure decision above supersedes
earlier statements about remaining pre-release obligations.

### 1. Rebuilt review releases verified

As of the 2026-11-04 owner update, the SmartBudget workbook has been revised for
ActiveX onboarding and blocked-state guidance. The RU Walkthrough and EN
Walkthrough have each been revised, and both RU and EN customer ZIP archives
have been rebuilt. These content/rebuild steps are owner-confirmed complete;
they were not independently inspected in this documentation sprint.

Excel 2021 detection, blocked-state detection, opening Trust Center and required
configuration are owner-verified. New owner evidence also confirms installed
desktop Microsoft 365 for Windows: Excel 2608, Click-to-Run, Current Channel.
Codex did not independently reproduce these external product tests. The final
R47 flow requires the user to change ActiveX settings manually, restart Excel,
then relaunch for a fresh availability check; SmartBudget does not change Office
security automatically. Safe Mode stays enabled; corporate policy may prevent
full functionality. Final RU/EN FAQ guidance now reflects this behavior.
Experimental SendKeys navigation is abandoned and is not public guidance.
32-bit Excel was not separately practically reproduced. This evidence boundary
remains internal; the supported product matrix includes both 32-bit and 64-bit
Excel and does not claim independent reproduction of every supported combination.

**R48 is complete in the dedicated review environment.** On 2026-11-06, final
independent read-only verification passed against `smartbudget_review` and
`product-releases-review-20261026`. Both rebuilt archives are published as
version **1.0**, with exactly one release and one active release per SKU.

| SKU | Product / ProductRelease ID | Archive | Size (bytes) | SHA-256 |
| --- | --- | --- | ---: | --- |
| `smartbudget-ru-standard` | 2 / 3 | `SmartBudget_v1.0_RU.zip` | 7,787,741 | `f51c7caccb66361bedf30e2954ce6695afd70d3e0a3b40407e11ee250e456bbf` |
| `smartbudget-int-standard` | 1 / 4 | `SmartBudget_v1.0_EN.zip` | 7,519,274 | `04a73ae37b3a002be7982b292f4cd58e3f9707ae9f62366f6a7095573ac41a45` |

For each language, local rebuilt ZIP size and SHA-256 matched persisted
`ProductRelease` metadata, R2 HEAD metadata, and downloaded R2 bytes. After
independent verification of zero `ProductRelease` references, the owner
confirmed manual removal of both old review objects through the Cloudflare R2
Dashboard without using `--delete-orphans`.
See [Gate 2 closeout](release_readiness.md#gate-2--review-productrelease-artifact-replacement)
for the reset and publication evidence.

The bilingual Walkthrough is the accepted detailed customer guide. A separate
Product Description remains excluded.

### 2. G1, G2A, G5 presentation and scoped Landing G7/G8 implemented

The R01–R55 mapping was completed against local HEAD `cd5190b` and independently
reviewed and accepted. The [implementation-state snapshot below](#release-uiux-implementation-mapping)
records accepted statuses, decision outcomes, implementation groups and
validation/operational dependencies. It is static repository analysis, not
runtime/provider validation or implementation completion.

**G1's accepted implementation end state is complete** against baseline
`df8ab87`: both language segments are visible, only the inactive segment links,
checkout path/currency/add-on state survives switching, and About/Products have
semantic active states. Successful booking rendering now shares locale-cookie
persistence. Unsent checkout email is not persisted; activating the current
language does not navigate or clear typed input. No R04+ functionality was added.

**G2A and the accepted G7/G8 Landing scope are implemented** against `7034dcb`:
Hero, resilience levels, future expense, PLAN/ACTUAL and reconciliation use the
approved RU/EN copy and supplied final assets. R05 removed the obsolete Landing
consultation block and Telegram CTA without replacement. **G9 is implemented
and locally validated** under approved D1. The
practical conditions and compatibility disclosure precede the concluding offer,
which links to Buy and contains the short optional consultation add-on note.
The Hero remains price-free. Landing reads the active catalog price and currency
for the exact locale SKU and omits the price when no single usable active price
can be established. Focused web and RU/EN Chromium checks covered the seven-block
Landing, price changes, compatibility disclosure, Buy navigation, language
switching and desktop/mobile fit using isolated catalog data.
G12 adds the Consultations entry and completes the public navigation portion of
R03.

**G2B/R04 is implemented and locally validated** under approved D2. The shared
public footer links to FAQ, Feedback and `mailto:support@neocitrix.com`.
The personal contact links were removed, and a repository search found no other
public rendering of those destinations. RU/EN web tests verified the footer
links, and Chromium verified footer navigation, locale persistence and fit at
1280 px and 375 px. On 2026-12-20, UX-001 public validation passed
18 page/locale checks, including the review topic and locale-preserving
links, and confirmed the Cloudflare support routing rule and inbound
delivery from an independent mailbox to the owner's Gmail Inbox. The
[UX-001 review](release_readiness.md#public-contact-and-social-link-boundary-ux-001)
is complete for the approved scope.

**Commercial Terms & Refund Policy Review — complete (2026-12-21).**
Production G15-A/B/C1/C2/C3 publication checks passed: both seller and policy
locales, the configured 2026-12-01 policy date, all 109 approved Appendix B
text blocks per locale, four product/consultation Checkout locale combinations,
FAQ summaries and links, and four existing RU/EN purchase emails from
December 4 and 13 (plain-text HTTPS policy URL and clickable HTML policy title).
Public D4/D6 wording is consistent with the approved terms. The owner-supplied
bilingual workbook EULA source contains no direct contradiction, but does not
explicitly state indefinite use of the purchased release, separate purchases
of new commercial releases, or stop-use/delete obligations after a full
product refund (D6/R54). The owner accepted this as non-blocking and deferred
EULA wording changes until the next planned SmartBudget release. No rebuild
of distributed workbooks or archives, R2 replacement, or new paid validation
is required for this review. This is not independent legal certification or
closure of separate refund-operation validation. See
[commercial terms consistency](release_readiness.md#commercial-terms-consistency).

**G5 About/Products presentation is implemented and validated** against
`9aec0b7`. R17 and R19 are implemented; R18 has the approved catalog content and
Windows conditions line. G6 now completes R18 with a localized link to the actual
FAQ compatibility section; G5 About/Products presentation is preserved.

`release_uiux_requirements.md` remains the durable source of what is required.
The owner completed [Gate 3 / R45 pre-deployment acceptance](release_readiness.md#gate-3--smartbudgetsite-uiux-implementation-and-repeat-review)
on 2026-11-23.

D4 and the November 14 decisions define the target refund, consent, request
and seller-information model. The [approved publication candidate](release_uiux_requirements.md#appendix-b--approved-refund-policy-publication-candidate)
requires synchronized publication and release-environment acceptance. The
owner completed and accepted the initial MVP legal and market-risk assessment
on 2026-12-04; independent legal certification is neither claimed nor required
by the owner.
The owner confirms all transactions to date are tests, with no commercial sales.
The first-release amendment defers bundle item accounting and preserves the
commercial launch cutoff for Product Refund Rate. R42 operations and R53 operational follow-up remain open. G15 publication
was verified on 2026-12-21. R55 excludes activation and DRM.
These are owner-approved product and architecture decisions.

The former isolated review environment used `smartbudget_review` and
`.env.review.local` (see the
[retired review-environment policy](operations.md#retired-visual-only-uiux-review-environment-do-not-use)).
It contained the two intended Standard SKUs, `smartbudget-ru-standard` at
2,990 RUB and `smartbudget-int-standard` at 49 EUR. RU and EN `ProductRelease`
1.0 archives were successfully uploaded and published through the existing
Admin/R2 workflow under the isolated `product-releases-review-20261026` prefix.
Review consultation offers were RU `addon` 3,900 RUB / `standalone` 5,900 RUB
and EN `addon` 69 EUR / `standalone` 99 EUR; bundle checkout totals were
verified as 6,890 RUB and 118 EUR. These review records and archives are
historical validation evidence, not an active local environment.

Four defects discovered during this review are corrected with focused
regression coverage: default reviews navigation selects the resolved UI
language's exact SKU and uses a valid family back link; buy-page language
persists into checkout through the shared rendering contract; checkout reserves
strong emphasis for Total; and Product Releases Admin displays Moscow-local
release timestamps without changing stored UTC values.

The former temporary review HTTPS check confirmed approved public GET routes
and Cloudflare denial of privileged, API, capability, and POST surfaces. The
[historical review evidence](operations.md#retired-visual-only-uiux-review-environment-do-not-use)
applies only to that retired review environment.

### 3. Production deployment and live validation

**Stage 1 Private Deployment technical update complete — 2026-11-28.** The
owner verified the private production checkout at `d76adb8`, healthy FastAPI
and PostgreSQL 16, and the deployed SEC-012 application controls and Lava.top
Checkout Return Flow. Private HTTP checks and the proxy network recreation
passed with Caddy inactive. See the
[deployment evidence](operations.md#private-deployment-evidence-and-pending-work).

**Stage 2 Controlled HTTPS Validation complete — 2026-11-28.** At closeout,
HTTPS was active behind the temporary operator VPN IPv4 `/32` allowlist, with
provider webhook exceptions disabled. The owner accepted the POST validation
deviation documented in the
[production evidence](operations.md#controlled-https-deployment-evidence).

**2026-11-29 production status, verified by the owner.** The corrected app
image at `33a61147e1d59b53c66a14e043cd14177e2f0909` rebuilt successfully and
replaced the FastAPI container. FastAPI and PostgreSQL are healthy. Alembic
current and head were both `9f3b1a7c2d84`, so the deployment needed no migration.
The running app reports `DOWNLOAD_TOKEN_TTL_HOURS=24`. Production credentials
and application configuration were preserved. Purchase email is enabled,
bundle checkout is disabled, and automated PostgreSQL backups remain operational.

The final public Caddy configuration served the site over HTTPS before the
owner stopped ingress after finding commercial readiness defects.
Calendly subscription creation returned HTTP 201, and Resend and Lava.top
payment webhooks are registered. Earlier external Calendly ingress probes and
18 local perimeter tests passed. The Admin authentication and branding
corrections are deployed. The earlier production token authentication passed.

#### Production commercial recovery checkpoint

**2026-12-01, verified by the owner.** Application revision
`df49c04758a5e8351a97a0919e3c29e8aa767a70`, which includes the R2 streaming
fix, was deployed to production and its container is healthy. The one-time
commercial catalog transfer committed. Production owns the live catalog.

| Offer | RU | INT |
| --- | --- | --- |
| SmartBudget | RUB 2,990 | EUR 35 |
| Standalone consultation | RUB 5,900 | EUR 69 |

All four Lava.top offer mappings were verified. Both v1.0 R2 archives were read
successfully and matched their recorded sizes and SHA-256 hashes. The transfer
reused the verified pre-transfer backup. The rollback journal and recovery
procedure are recorded in [Operations](operations.md#production-recovery-and-commercial-catalog-transfer).

Seller information is configured, and the refund policy publication date is set
to `2026-12-01`. Production Telegram and SMTP transport tests succeeded. All
four operational notification flags are enabled. The consultation capacity limit
is 4 and its warning threshold is 3.

Eight operational systemd service/timer pairs and the existing PostgreSQL backup
timer are installed. Seven jobs succeeded through scheduled execution. Purchase
Email Recovery succeeded through manual systemd activation. All eight runs
exited with code zero in 3–4 seconds. The observed VPS baseline supports the
current deployment without scaling. [Job and VPS evidence](operations.md#production-operational-job-evidence)

At the 2026-12-01 commercial recovery checkpoint, Caddy was intentionally
stopped. On 2026-12-04, the owner authorized public HTTPS access for ordinary
visitors during live validation. Caddy is running, the public site is
reachable, and the owner verified HTTP 200 responses for the public entry,
product, consultation, seller-information, and refund-policy pages, with HTTP
redirects from HTTP to HTTPS. The production Caddyfile matches the repository
hash and passes Caddy validation. Production Compose configuration is valid;
the app and PostgreSQL containers are healthy.

The verified runtime configuration reports `APP_ENV=prod`, the production
hostname and public URL, and the production Lava.top API endpoint. Purchase
email and all four operational notification flags are enabled; seller and
refund-policy information is available. Configuration-presence checks passed
for the required provider, R2, SMTP, and Telegram credentials. Secret values
were not displayed.

Production application deployment completed on 2026-12-04 at revision
`1e9c79d653d889984af606aa77295ef79179dbb6`, following the app-only update from
`6a03c39`. The image rebuilt successfully and the new app container became
healthy; PostgreSQL and Caddy remained running. The commit contains no database
migration; production database and application heads remained
`9f3b1a7c2d84`. Public checks returned HTTP 200 for `/`,
`/products/smartbudget`, `/about`, `/consultations`, and
`/legal/refund-policy`; legacy `/products` returned HTTP 308 to `/`, preserving
the query string. English and Russian canonical, Open Graph, Twitter, and
hreflang URLs were verified.

#### First live customer-journey checkpoint - 2026-12-04

The owner completed two real pre-release production purchases: SmartBudget
Standard for EUR 35 and standalone SmartBudget Consultation - 60 minutes for
EUR 69. Lava.top showed confirmed payment and sent buyer and seller emails for
both; SmartBudgetSite also delivered the product download email and consultation
booking email. This confirms provider payment and the corresponding
SmartBudgetSite customer-delivery paths for these two transactions. The email
evidence does not by itself establish which authoritative confirmation path
(webhook or recovery processing) handled each payment.

For the product, the protected download page opened, both files in the archive
opened, SmartBudget launched, and Onboarding started after ActiveX was enabled.
A Chrome DevTools timezone override changed the displayed expiry time to the
emulated browser timezone, confirming that the page does not hardcode Moscow
time.

The browser remained on Lava.top after both confirmed payments instead of
returning to `/payment/result`; the consultation success overlay had no visible
close control. The consultation payment flow was initially reported to display the generic
`Digital Product SmartBudget` descriptor, although Lava.top buyer and seller
emails correctly identified `SmartBudget Consultation - 60 minutes`.

**WQ-012 closed.** Subsequent review of the available Lava.top Sale record and
EUR 69 invoice showed the correct consultation title. SmartBudgetSite sends
the configured `offerId`, not a product title or description, when creating
the invoice. The exact location of the originally reported descriptor and
its cause could not be established. No configuration or implementation defect
was confirmed. The owner accepts this as a non-blocking observation: no
provider configuration or code changes and no dedicated test payment are
required. Reopen only if new concrete evidence becomes available.

The protected download page did not explain the purpose of its support
reference, and clicking Download produced no clear visible feedback while
allowing another download. Repeat downloads during the token-validity period
remain available; strict one-time completion and automatic completion detection
are intentionally deferred. Both checkout initiation flows took several
seconds without visible processing feedback, creating a duplicate-click risk.
These observations were recorded as WQ-009 through WQ-013 in the external
Working Queue.

**WQ-010 resolved.** Production revision `f5f8dbc` replaced the visible
download-page reference and copy control with the localized **Report a
download problem** link. The link carries the `DL-*` reference when available.
Feedback displays a resolved reference as readonly context, so customers can
report a download problem without copying the reference. See the [Feedback
prefill flow](architecture/feedback.md#download-support-flow-prefill).

Public HTTPS validation is not the official commercial launch. The final
commercial release authorization and UTC cutoff remain pending. Functional
Freeze continues. Product payment, customer email, protected download, archive
opening, workbook launch, and Onboarding have been validated in production.
The browser return remains open under [REL-001](release_readiness.md#commerce-and-fulfillment-rel-001)
while awaiting Lava.top clarification. Consultation integration,
release-environment acceptance, and operational readiness have outstanding
checks under the release gates. Reuse completed infrastructure preparation
unless a concrete defect or changed prerequisite warrants it.
[Remaining release gates](release_readiness.md#gate-4--production-deployment-and-live-integration-validation)

The local ordinary pytest baseline was restored before Stage 3 with 1,326
passed and 29 skipped after updating the bilingual approved-copy comparisons.

#### Checkout and download UX hardening

WQ-013 is implemented for product and standalone consultation checkout and was
deployed on 2026-12-08.
Valid submissions announce payment-page preparation in RU/EN and disable the
submit button while the native POST proceeds. A spinner appears inside the
button alongside its existing label. The button dimensions stay stable, and the
form reserves space for the localized message. Reduced-motion mode shows a
static indicator. Returning to the form
restores the controls and hides the spinner. Each form has a fresh, signed,
single-use attempt. The route
claims it atomically before payment orchestration. A claimed attempt stays
spent through later failures.
Recovery requires opening and submitting a fresh form. The customer is asked
to check the prior outcome and contact support if unsure about paying again.
The [commerce architecture](architecture/commerce_and_delivery.md#checkout-form-attempts)
records the 30-minute lifetime, bounded claims, and single-worker and restart
behavior. Sale transaction rules, Lava.top redirect, and rate limits continue
to apply.

WQ-011 is implemented and deployed as of 2026-12-08. The protected download page shows a localized
initiation message and keeps the button available for repeat downloads under
the existing entitlement rules. The RU/EN FAQ directs customers to **Report a
download problem** on that page and explains automatic support prefill.

Local validation passed 125 focused pytest cases, 1,504 ordinary regression
cases with 20 skips, and 32 Chromium cases. Browser coverage includes RU/EN
processing, native validation, keyboard submission, recovery and history
navigation in both checkout flows, and repeat download and expiry behavior.
The subsequent spinner correction passed all four focused Chromium cases,
covering both checkout flows and languages, stable button and message dimensions,
reduced motion, and browser history restoration.
Payment-provider and storage responses were mocked.

The owner verified English product and standalone consultation checkout
rendering in production on 2026-12-08 without submitting either form. The
English FAQ displays the updated Report a download problem guidance. Sales
Admin visual checks confirmed the default two commercial Sales, three pending
Sales with neutral provider-pending explanations, zero Sales requiring payment
review, and the expanded purchase recovery form. No new test purchase or
recovery preparation was performed. Live checkout submission, spinner and
duplicate-submit behavior, protected download initiation, interrupted and repeat
R2 downloads, and recovery preparation/email delivery remain unverified in
production. Existing WQ-009 browser return work remains open.
See [deployment evidence](operations.md#2026-12-08-checkout-and-payment-reconciliation-deployment-evidence).

#### WQ-023 daily Lava.top reconciliation

Implemented and active in production in the existing Lava.top Recovery and
Alert Dispatcher jobs. The batch validates the historical control and completed invoice pages,
then reconciles exact matches through the existing locked payment flow. The
checkpoint advances after durable payment or review outcomes. Unknown ownership
and conflicting evidence remain visible per invoice, with deduplicated
provider-level incident episodes. The migration adds operational state and
preserves the Sale and SaleItem schemas.

The initial focused and PostgreSQL-enabled suite passed 101 tests. The review
correction passed 56 focused tests, two isolated PostgreSQL tests, and 1,531
ordinary regression tests with 22 skips. PostgreSQL verified the migration,
existing-data preservation, the downgrade guard, recovery and webhook
concurrency, and restored aged polling after a failed batch transaction.
Provider and notification traffic was mocked.

The batch defaults to disabled. The `validate` mode keeps ordinary aged
individual polling active during initial and scheduled production acceptance.
Only owner-approved `active` mode suppresses healthy-case aged polling, with
automatic fallback after a recorded batch error or stale progress.
Production deployment and Stage B passed on 2026-12-08. The historical control
and December 4 window were validated against live Lava.top responses. The
initial reconciliation matched one paid and one refunded Sale, retained three
pending Sales, preserved one download entitlement, one consultation entitlement
and two purchase-email delivery records, and created no review evidence,
provider incidents or notifications. The checkpoint advanced to December 5
00:00 UTC with no error. Persistent `validate` configuration was applied;
the existing timer's 19:31 UTC pass completed the next historical window
and advanced the checkpoint to December 6 00:00 UTC, with aged polling retained.
Stage C passed on 2026-12-09. Historical catch-up reached December 8 00:00 UTC
on December 8 at 19:41 UTC. The scheduled daily pass at 00:01:06 UTC on
December 9 advanced the checkpoint to December 9 00:00 UTC using three requests
with aged polling retained. The checkpoint had no error and a zero provider
failure streak. All five Sales, entitlement and purchase-email delivery counts
remained unchanged; review evidence, provider incidents and notifications
remained empty. Stage D passed with explicit owner approval on December 9:
the app was recreated healthy with runtime mode `active`, and the scheduled
16:21 UTC pass returned `aged_polling=false`, `not_due` and overall success.
The temporary configuration backup was removed with owner approval. All four
activation stages are complete. Live late-payment recovery and real
provider-incident alert delivery remain externally unverified.
[Architecture](architecture/commerce_and_delivery.md#wq-023-daily-lavatop-reconciliation)
and [activation gate](release_readiness.md#wq-023-lavatop-batch-activation-gate).

#### Production consultation booking and rescheduling

The first production Calendly booking succeeded. The customer saw the
confirmation page and received the confirmation email, Google Meet details,
and calendar invitation. The customer then rescheduled successfully and
received a new confirmation email.

At this initial checkpoint, independent verification remained open for the
booking-to-entitlement match, original-to-successor Event/Invitee linkage,
persisted entitlement disposition, and live webhook delivery and processing.
The 2026-12-14 Production checkpoint below confirms persisted booking linkage
and processing of both subscribed Calendly event types. It does not claim
independent reconstruction of the complete original-to-successor URI chain or
separate Production replay/deduplication behavior.

#### Consultation disposition checkpoint - 2026-12-05

The owner deployed WQ-016 at revision
`c22a3c8dd79521a585d979efadec8b5c0defc27b`. The production database and
application Alembic heads both matched `9f3b1a7c2d84`. The application
container became healthy, and PostgreSQL and Caddy remained healthy. `/`,
`/products/smartbudget`, `/consultations`, and `/legal/refund-policy` each
returned HTTP 200. The owner visually inspected the redesigned Admin Sale
Details and Refund Requests pages in production.

For Sale #4, the owner manually executed and verified the EUR 69 standalone
consultation refund in Lava.top and confirmed the internal Refund Operation
using `original_provider`. The Sale reached `refunded` and the operation
reached `confirmed`. Booking access for entitlement #1 was closed. The owner
independently verified the Calendly meeting disposition as `cancelled`, with
`verified_at` populated. Both the invitee and organizer received cancellation
emails. The entitlement retained `booked` as booking history.

Refund Request #1 showed the correct customer and Sale linkage. The editable
Gmail draft opened with the correct recipient, subject, amount, product, and
purchase reference. The owner sent the email, verified receipt in Gmail, and
then separately recorded the first response and closed the request in Admin.
It reached `closed` and displayed **Request completed**, with
`first_responded_at` and `closed_at` populated. Refund confirmation and the
two request lifecycle actions were separate.

The owner verified the complete administrative refund journey for this
standalone consultation. See the [manual full refund workflow](operations.md#manual-lavatop-full-refund)
and [refund request workflow](operations.md#refund-request-lifecycle). The
[pre-sale gate](release_readiness.md#refund--cancellation-policy-and-consent--mandatory-pre-sale-gate)
tracks the remaining R53 and refund validation.

#### Feedback alert deployment checkpoint (2026-12-06)

The owner authorized and verified a controlled production update from
`c22a3c8dd79521a585d979efadec8b5c0defc27b` to
`cfaa8ea4e5580d4cdc3a5ab121bdb4a23c12a1b8`.

Before deployment, the PostgreSQL backup service completed at 17:50:17 UTC.
It created `smartbudget-auto-20261206T174957618471Z.dump` (117,659 bytes)
and reported `status=completed`, `local_pruned=1`, and `remote_pruned=1`.

The production checkout was fast-forwarded to the target revision and was
clean. The new app image built successfully. The database was at Alembic
revision `9f3b1a7c2d84`; the image exposed the single head
`d70fa8bc2194`. The migration was applied successfully, and Alembic current
became `d70fa8bc2194`. The `feedback_notifications` table exists and contained
zero rows at verification.

The app container was replaced and became healthy. Its new container ID is
`f87385c0361f0d541b6de9b01a3f52ab463669cbe3cd1a4982ccfdecf4a7f3de`.
PostgreSQL remained on container
`9ba7bb34df05d09f01261c886256fa34bc78b63df36e969b35638f1c141f4b55`, and Caddy
remained on container
`c72f2c1011c0d43944cf6ed6f4891dbde72b92ccfa0c534ffe78bb5d209eb080`.
The internal `/v1/health` check returned HTTP 200. Public `/products`
redirected with HTTP 308 to `/`; the final HTTP 200 response rendered the
Products catalogue at the root URL.

The existing `smartbudget-alert-dispatcher.timer` remained active and continued
its scheduled once-per-minute runs. Runs from 17:55:30 through 18:04:30 UTC
completed with exit status 0. The Feedback result reported
`status=completed`, `selected_feedback=0`, and `attempted=0`.
`PURCHASE_ALERT_DELIVERY_ENABLED` was confirmed `True` in the running app.
No test Feedback records were created in production and no real Telegram or
SMTP notification was sent. This verifies deployment, scheduled invocation,
and empty-queue handling only; end-to-end live Feedback delivery remains open.

This deployment does not constitute authorization or completion of the first
public commercial release. See the [deployment and operational evidence](operations.md#production-operational-job-evidence)
and [remaining release gates](release_readiness.md#gate-4--production-deployment-and-live-integration-validation).

#### Feedback Support Workspace deployment checkpoint (2026-12-07)

The owner verified production at `f5f8dbccb4adf63d3144609877cb4c676a7e70a6`.
The new app and PostgreSQL were healthy, and Caddy remained running. The
[operational evidence](operations.md#2026-12-07-feedback-support-workspace-deployment-evidence)
records the backup, read-only legacy-category check, Alembic parity, and
HTTP smoke checks. The [workspace closeout](#feedback-purchase-and-download-support-workspace-closeout)
records the owner’s browser observations and the deferred live validation.

#### Production deployment checkpoint (2026-12-13)

Production now runs revision `3c05347ec6cca28b508d543b9d12eafc103fa9f1`
at Alembic `d24bc8f741e6`. The earlier deployment of `1813a8f` included
WQ-020 (simplified Calendly Share provisioning), WQ-022 (administrator emails
for final consultation cancellations), WQ-018 (composition-sensitive refund
acknowledgements), and WQ-019 (compact purchase email buttons).
The subsequent WQ-024 deployment added Share provisioning incident monitoring
without a schema or configuration change. Infrastructure and operational
checks passed for both deployments. The accepted closures of WQ-012, WQ-017, and WQ-021 remain in
effect. See the [deployment evidence](operations.md#2026-12-13-production-application-deployment-evidence)
and [remaining customer-journey validation](release_readiness.md#2026-12-13-deployment-validation-boundary).

#### Production application deployment checkpoint (2026-12-14)

On 2026-12-14 production advanced to `cf6e5853f392158419a4c909e877e672388c2e08`.
This app-only deployment delivered the final local remediation:
WQ-009 Payment Result, WQ-025 consultation booking language and expiry display,
WQ-027 refund reference input handling, the approved purchase-email signature
format, and the WQ-026 Calendly cancellation operator procedure. No migration
was required; Alembic remains at `d24bc8f741e6`.

The replacement application and PostgreSQL containers were healthy. Caddy
continued running. `/v1/health`, `/`, `/consultations`, `/faq`, and `/feedback`
returned HTTP 200. The `/products` alias redirects to `/`, where the Products
catalogue returns HTTP 200. All nine systemd timers were restored and verified
active; no systemd units were failed. The post-resume Lava.top Recovery pass
completed successfully with no work due. See the
[deployment evidence](operations.md#2026-12-14-final-release-remediation-deployment-evidence).

No new purchase, payment, refund, or booking was created for this verification.
Deployment and HTTP smoke checks alone do not establish live validation of the
revised payment-return, purchase-email, or refund customer journeys. The
subsequent Production evidence for Calendly booking, final cancellation
processing, and administrator notification is recorded in the
[2026-12-14 Calendly webhook validation checkpoint](#production-calendly-webhook-validation-checkpoint-2026-12-14).
Other remaining customer-journey checks stay subject to the
[release validation boundary](release_readiness.md#2026-12-13-deployment-validation-boundary).

#### Production SEO-001 deployment checkpoint (2026-12-20)

Production now runs `0aa2421c897879a3d63b0dfe0779150c5648d9ad`.
The app-only deployment preserved Caddy, PostgreSQL, configuration and
Alembic revision `d24bc8f741e6`. The app and database were healthy, nine
timers were resumed and no units were failed. The latest daily archive
was present by filename before deployment. Public discoverability checks and
the owner's Telegram preview passed. See the
[deployment and validation evidence](operations.md#2026-12-20-seo-001-deployment-and-public-validation).
No new payment, refund or booking was created.

#### Production Calendly webhook validation checkpoint (2026-12-14)

A read-only Calendly API lookup using `scope=user` returned exactly one
subscription: `21dad831-fd5b-4358-8ac2-ba8b652119d1`. It is `active`, includes
`invitee.created` and `invitee.canceled`, and targets
`https://smartbudget.neocitrix.com/v1/webhooks/calendly`. The earlier
`scope=organization` lookup returned no records because this subscription is
user-scoped. The check did not create, modify, or delete a subscription.

Existing Production records corroborate both subscribed event paths:

- **`invitee.created`:** Sale #6 / entitlement #2 retains `status=booked`,
  `booking_provider=calendly`, `booked_at`, and the final provider Event and
  Invitee URIs. The current application call graph has a single path for
  persisting initial and rescheduled booking linkage: `invitee.created` through
  `process_calendly_webhook()` and `reconcile_booking_confirmed_event()`. The
  persisted linkage is Production evidence that this path executed.
- **`invitee.canceled`:** Cancellation Notification #1 references the same
  final Invitee and reached `delivered` in one Resend attempt. It was created
  at `2026-12-13 14:11:20 UTC` and delivered at `2026-12-13 14:11:33 UTC`.
  The only application enqueue call is reached through the final-cancellation
  `invitee.canceled` handler. Before queuing, the service verifies the Invitee
  and Scheduled Event as canceled through Calendly API and matches them to the
  entitlement.

Sale #6 later reached `refunded` after the cancellation was independently
verified at `2026-12-13 15:03:21 UTC`; entitlement #2 retained `booked` as
historical booking state. This preserves the distinction between booking
history, provider cancellation, and refund disposition.

The active subscription and persisted side effects establish Production
processing of `invitee.created` and a verified final `invitee.canceled`,
including administrator notification delivery.

Focused regression coverage in
`tests/test_consultation_cancellation_notifications.py` exercises reschedule
suppression, repeated final-cancellation delivery, concurrent duplicate
insertion, and final cancellation after multiple reschedules. The file includes
PostgreSQL integration coverage for concurrent duplicate insertion and final
cancellation after multiple reschedules. This is automated regression
evidence, not separate Production observation of replay or reschedule-
suppression events. The full original-to-successor Event/Invitee URI chain has
not been independently reconstructed from the evidence reviewed here. Do not
manufacture Production events or additional paid transactions to close these
observations.

### Pre-release operational readiness

G13D Purchase Delivery Monitoring is implemented and its timers are installed
in production. The Alert Dispatcher scheduled runtime was verified on
2026-12-06, including the new Feedback pass with an empty outbox. Scheduled
Purchase Email Recovery execution evidence and real business-event delivery
remain open under the [G13D release gate](release_readiness.md#g13d--purchase-delivery-monitoring).
On 2026-12-18 the public HTTPS monitor and five Better Stack heartbeats were
confirmed configured and Up. See the [operational monitoring review](operations.md#2026-12-18-operational-monitoring-review)
for current resource diagnostics, remaining coverage gaps and alert validation.
R53-3 — Customer Receipt Retry is deployed. Live receipt recovery remains open.

WQ-018 was deployed on 2026-12-13. The receipt-cookie confirmation page and
customer acknowledgement email use the same copy selected from the saved
refund request composition and language. Focused validation covers both
languages, all composition branches, submission replay, receipt recovery,
and the Admin response workflow. Live receipt delivery with the revised copy
remains unverified.
WQ-027 was deployed in `cf6e585`; the refund form's purchase reference
input now accepts pasted whitespace for the existing normalization and exact
validation. Live customer use of the revised form remains unverified.

#### Owner-approved remaining pre-release sequence

Receipt retry, refund and cancellation workflows, consultation capacity, and
product-only administrative recovery are implemented. G15 policy and
seller settings are configured in production. Public HTTPS visitor access for
live validation opened on 2026-12-04. The first live product and standalone
consultation purchases and customer-email deliveries were verified, and the
product archive, workbook launch, and Onboarding were checked. Browser return
failed for both payments. WQ-009 is now deployed: the result page performs a
read-only lookup by the exact Lava.top invoice and distinguishes confirmed
purchase-email delivery. The previously observed provider return still lacked
`invoiceId` and `status`; the revised live browser-return behavior therefore
remains unverified. The owner-approved initial MVP legal and market-risk
assessment is complete (2026-12-04). UI/UX acceptance is complete. The core
Calendly subscription and both webhook event paths were verified on
2026-12-14. Follow the
[four-stage rollout](release_readiness.md#gate-4--production-deployment-and-live-integration-validation)
for remaining release-environment checks and outstanding consultation
observations recorded in the [release validation boundary]
(release_readiness.md#2026-12-13-deployment-validation-boundary).

**Functional Freeze — owner-approved on 2026-11-20.**

The approved baseline is commit `35b0176`
(`docs: defer consultations FAQ to UI UX polish`).

The first-release feature scope, approved business behavior, and architecture
are frozen. No additional features or speculative enhancements are authorized.

Permitted follow-up work includes regression fixes, release-blocking security
or correctness fixes, required legal compliance changes, deployment, and
operational validation. Material scope or architecture changes require explicit
owner approval.

Functional Freeze does not close the outstanding operational, production
deployment, or live-validation gates. The owner-approved initial MVP legal and
market-risk assessment is complete; reopen it only for a concrete new
requirement or material change to the approved launch scope.

Local implementation and validation are tracked separately from deployment
and live validation. Existing release gates and publication prerequisites
still apply. After launch, SmartBudgetSite moves to maintenance and the
primary development focus returns to SmartBudget Excel.

Consultation sales use the global outstanding workload and a durable manual
suspension in Admin. The existing Alert Dispatcher command also runs a
separately enabled capacity pass with its own outbox. Capacity configuration,
scheduled execution, and both alert transports still need release-environment
validation.

Operational readiness means minimizing routine manual administration, alerting
the operator in time to act, providing safe recovery procedures, and reliably
meeting customer obligations. Use the approved
[R42 and R53 refund and request rules](architecture/commerce_and_delivery.md#approved-refund-rules-and-customer-requests-d4),
the [operator workflow](operations.md#pre-release-refund-operations), and the
[consultation capacity boundary](architecture/consultations.md#operational-capacity).
Lava.top refund initiation requires manual provider action. Routine preparation,
tracking and follow-up can be supported within the approved workflow.

Keep optional enhancements outside the release gate unless they address a
demonstrated release-critical gap.

### Feedback Purchase and Download Support Workspace closeout

The 2026-12-07 sprint closeout records both committed and pushed workstreams
as **Independent Review A — Approved** and deployed to production.

- **Workstream A — Feedback Classification & Purchase Identification**
  (`d2c2c83`) replaced the combined category with three private purchase
  support topics, added optional `PAY-*` intake, and retained protected
  `DL-*` prefill.
- **Workstream B — Feedback Admin Support Workspace** (`f5f8dbc`) added the
  filtered Overview and case detail with purchase identification, diagnostics,
  and separate G13B/G13C recovery actions. Ordinary replies and manual
  resolution remain independent. See the [Feedback
  architecture](architecture/feedback.md#purchase-and-download-support-workspace).

**Reported automated regression evidence.** Workstream A focused pytest
passed 316 cases, and Workstream B focused pytest passed 147 cases.
The full ordinary suite recorded 1,492 passes and 20 skips. The skips cover
opt-in PostgreSQL and Caddy environments and a Linux-specific `flock` check.
Chromium passed 25 public Feedback and download regression cases and two
Admin workspace cases covering desktop and mobile. A separate normal refresh
loaded the new Feedback script after the previous version had been cached.
Local recovery checks used isolated fixtures and mocked delivery.

**Owner-verified production visual checks.** The English Feedback form showed
all six supported categories, including the three new support topics, with
`purchase_or_download_issue` absent. Selecting **Product delivery or download
issue** displayed the guidance, contact email, and optional **Purchase
reference** field with the `PAY-XXXXXXXXXXXXXX` placeholder and explanatory
text. Protected Feedback Overview loaded in Admin with zero Open, Resolved and
Total counts, Open selected by default, and the category filter, search,
pagination and empty state visible. These observations cover page rendering
and the selected form state. Functional coverage for the Admin filters and
operations comes from the automated regressions.

**Deferred live validation.** The owner directed that artificial production
Feedback records must not be created solely for validation. Actual submission
and persistence, live Telegram/SMTP Feedback alert delivery, the populated
Feedback Detail Workspace and purchase identification, and live recovery
preparation and recovery-email delivery remain unverified in production.
The owner accepted deferring those checks until genuine customer requests
require the workflow and approved closing the sprint with those limits.
The [commercial release gates](release_readiness.md#gate-4--production-deployment-and-live-integration-validation)
continue to govern public launch.

### Ongoing release-readiness validation

Continue manually validating complete end-to-end user journeys as major
functionality is completed.

Each discovered issue should be evaluated for:

- browser regression coverage;
- backend regression coverage;
- documentation improvements;
- user experience improvements.

Treat release readiness as an incremental activity rather than a final project
phase.

## Release UI/UX implementation mapping

**Completed and accepted:** static repository analysis of R01–R55 against
`cd5190b3ed0ee109e5f4983842c89a70571f0219` (`docs: freeze pre-release UI UX
requirements`), closed out on 2026-11-04. The independently reviewed statuses
formed the accepted implementation-state snapshot. The table now includes the
G1 and scoped Landing updates recorded below; it is not a new requirements register or release backlog. Requirements/copy remain owned by
`release_uiux_requirements.md`; release gates remain owned by
`release_readiness.md`.

The original analysis inspected repository code, templates, translations, CSS/JS,
models, services, repositories, tests, migrations and existing images. It read
tests without running them and performed no runtime/browser/provider validation,
database inspection, release operation, or architecture/business/legal decision.
Later implementation and validation evidence is recorded separately.
Workbook and Walkthrough completion is
owner-reported. The independent R48 archive checks above establish review
artifact integrity.

Statuses distinguish existing behavior (`Implemented`), incomplete behavior
(`Partial`), missing approved implementation (`Required`), pending runtime or
provider proof (`Requires validation`), completed operational verification
(`Validated`), unresolved approval (`Requires decision`), and work outside
first release (`Deferred`). None was established as `Not applicable`.
The owner-approved D1–D6 outcomes below guide the remaining work.

| ID | Current status | Current state / remaining gap | Decision or validation dependency |
| --- | --- | --- | --- |
| R01 | Implemented | Shared RU/EN segments expose the active language as a non-link current state; inactive link supports keyboard/focus. | G1 focused/browser validation complete |
| R02 | Implemented | Shared query-relative switch replaces only lang and retains path, exact product/currency and add-on state. Unsent email is intentionally not persisted. | Both directions, editions/currencies and absent/off/on add-on tested |
| R03 | Validated | `/` serves the product catalogue with HTTP 200. `/products` redirects permanently to `/` with HTTP 308 and preserves the query. Shared navigation links to `/about`, `/` and `/consultations` with locale continuity and active states. The SmartBudget mark links to `/` on product pages and product Checkout. The English catalogue canonical, Open Graph and Twitter URLs use the configured public origin plus `/`; the Russian equivalents use `/?lang=ru`. Both localized catalogue responses declare reciprocal `hreflang` links. About has its own plain-text header. Consultations, booking, the shared payment result and other public pages show the creator's name as plain text. | Canonical-root and localized canonical/hreflang behavior verified in 84 focused local web tests. Earlier pre-deployment acceptance under R45 |
| R04 | Implemented | The shared RU/EN public footer has FAQ, Feedback, Leave a review and the official support email. Personal contact links are removed. | G2B and UX-REVIEW-01 locally validated; UX-001 public validation passed on 2026-12-20 |
| R05 | Implemented | Obsolete Landing consultation heading, text and Telegram CTA are completely removed in RU/EN; no replacement consultation block. | G2A complete |
| R06 | Implemented | G12 adds public Consultations navigation, catalog and standalone Checkout on the G11 payment boundary. | [Production purchase](#first-live-customer-journey-checkpoint---2026-12-04) and [booking evidence](#production-consultation-booking-and-rescheduling) |
| R07 | Implemented | All seven Landing sections render in the approved RU/EN order. The Hero CTA opens the on-page demonstrations. | G7–G9 locally validated |
| R08 | Implemented | Hero is price-free. The concluding offer displays the exact locale SKU's usable active catalog price and currency and links to Buy. | G9 locally validated with isolated catalog data |
| R09 | Implemented | Landing uses a shared screenshot macro, consistent semantic sections, localized copy keys and locale-specific asset paths; maintenance convention recorded below. | G7 foundation complete |
| R10 | Implemented | The obsolete consultation block is gone. The concluding offer contains only the approved optional add-on note. | G9 locally validated |
| R11 | Implemented | All ten owner-supplied final assets are used by locale without byte changes; linked originals, meaningful localized alt text and keyboard-pannable viewports are implemented. | Scoped G7/G8 browser checks complete; separate release/workbook validation remains open |
| R12 | Implemented | First five Landing sections use text-led hierarchy, wide readable demonstrations and a responsive reconciliation pair instead of uniform feature cards. | Scoped G7/G8 desktop/mobile checks and pre-deployment R45 acceptance complete |
| R13 | Implemented | Approved future-expense copy/caption and exact supplied warning screenshot render in RU/EN. | Supplied numerical data unchanged; G8 browser checks complete |
| R14 | Implemented | Approved preserved-PLAN/updated-ACTUAL explanation and exact supplied transition image render in RU/EN. | Supplied example unchanged; G8 browser checks complete |
| R15 | Implemented | Approved reconciliation explanation/caption and labelled before/after supplied screenshots render as a responsive pair. | Supplied example unchanged; G8 browser checks complete |
| R16 | Implemented | Landing renders the four approved practical benefits and the visible compatibility disclosure. | G9 locally validated |
| R17 | Implemented | `/about` renders the complete approved 5.2 RU/EN biography with the creator's name as H1 and localized canonical and social URLs. The SEO-001 tab titles are `Andrey Khokhlov — SmartBudget` (EN) and `Андрей Хохлов — SmartBudget` (RU). The header, biography, portrait and social copy are unchanged. The portrait renders at 350 px on desktop and up to 320 px on mobile. The narrative is left-aligned. | Amended titles verified in local web tests. Earlier G5, desktop/mobile Chromium and pre-deployment R45 acceptance cover the presentation. SEO-001 public title verification passed on 2026-12-20 |
| R18 | Implemented | The price-free SmartBudget card has a primary Buy link to `/products/smartbudget/buy`, a secondary product-details link and a localized system requirements link that opens the relevant FAQ question. | See [UX-PROD-01](#ux-prod-01-products-purchase-cta) for amendment and verification |
| R19 | Implemented | Products uses one restrained bordered card with a blue primary Buy link and an underlined secondary details link. | G5 and UX-PROD-01 RU/EN checks and pre-deployment R45 acceptance complete |
| R20 | Implemented | Buy uses equal cards with localized product-language labels, the same-features explanation and catalog-owned prices. | G10 locally validated |
| R21 | Implemented | Buy describes the optional 60-minute online setup session and booking instructions after payment. The add-on price and availability come from the catalog. | G10 locally validated. Booking platform validation remains separate |
| R22 | Implemented | Checkout shows the selected product, language and item prices under Your order, emphasizes Total, and preserves email and hosted payment initiation. | G10 locally validated |
| R23 | Partial | Product Checkout explains download delivery and bundle booking. Standalone Checkout explains only booking instructions and the protected booking link. | Release-environment delivery validation remains open |
| R24 | Implemented | Full-width primary submit and contained native file picker with visible focus. | Attachment types, limits and retry retention preserved |
| R25 | Implemented | Approved RU/EN post-submit guidance and prominent localized confirmation with message ID. | Existing status and alert announcements retained |
| R26 | Implemented | Customers-only review label and pre-purchase General question available. | Verified purchase remains required for reviews, with optional email for general enquiries |
| R27 | Implemented | General Feedback and successful reset select the required empty topic. The direct public review link preselects the buyer-only review topic. | Download-support preselection and prefill retained |
| R28 | Implemented | Landing shows Reviews when the exact public-language SKU has published product feedback. | Shares SKU routing with /reviews and publication filters with the public list |
| R29 | Implemented | Direct Reviews pages for existing products show one approved RU/EN empty message and a link back to SmartBudget. | Unknown product slugs return 404 |
| R30 | Validated | Localized native accordions render About SmartBudget (4), Before You Buy (7), Purchase and Delivery (7), Consultations (8), and Support and Refunds (5). | [Local coverage](#r30-consultations-faq) and pre-deployment R45 acceptance complete. R39 live validation remains open. |
| R31 | Implemented | Exact approved 5.6.1 RU/EN four-question overview, including final expanded audience answer, replaces legacy FAQ. | G6 focused web/browser validation complete |
| R32 | Implemented | Landing, Buy and Checkout display the compatibility disclosure. Buy and Checkout use four paragraphs with emphasis on unsupported platforms. Products links to the FAQ requirements, which include Microsoft links and manual/restart guidance. | Pre-purchase presentation locally validated. See [UX-CHECK-01](#ux-check-01-checkout-compatibility-link-removal). |
| R33 | Implemented | G14 publishes all seven approved Purchase and Delivery questions in RU/EN, with Feedback and support email links. | Repeat review in the release environment |
| R34 | Partial | Landing, Buy, Checkout and Consultations use catalog prices. Consultations shows matching add-on pricing for information. | Remaining applicable FAQ disclosures and release-environment catalog validation |
| R35 | Implemented | New download entitlements default to 24 hours. RU/EN product and bundle emails show the 24-hour notice. Delivery blocks known-expired download links. | Verify the release configuration and validate delivery in the release environment |
| R36 | Implemented | The public download page shows expiry in the browser timezone with its offset and a server-rendered UTC fallback. Chromium verified DST, fractional offsets and download submission without JavaScript. | Release-environment download validation |
| R37 | Partial | Expired-link pages explain indefinite use and provide the existing Feedback support path with support reference and prefill. Local GET and POST checks cover expiry and token confidentiality. | Verify real interrupted and repeat downloads and the deployed support path |
| R38 | Partial | G12 presents standalone and add-on options distinctly with catalog prices and neutral online format wording. [UX-CONS-01](#ux-cons-01-public-consultations-presentation) updates the public booking copy and unavailable notice. [UX-CONS-02](#ux-cons-02-mobile-consultations-layout) refines the mobile layout. | Guest access, screen sharing, and meeting-platform fallback checks remain open |
| R39 | Requires validation | R39-A implements Share provisioning and booking reconciliation. R39-B implements expiry revocation. R39-C coordinates access closure, early revocation and meeting disposition. | [Outstanding Calendly integration and disposition checks](release_readiness.md#refund--cancellation-policy-and-consent--mandatory-pre-sale-gate) |
| R40 | Partial | G13 renders the approved subjects and copy for all three order compositions in RU/EN from the stored Sale language. All six variants include the permanent Sale-level PAY reference. G15-C3 adds refund and cancellation summaries with conditional policy links to product-only and standalone consultation emails. | [Production purchase emails](#first-live-customer-journey-checkpoint---2026-12-04) and [Calendly confirmation emails](#production-consultation-booking-and-rescheduling) verified for the observed journeys |
| R41 | Partial | G15-B implements the bilingual policy page and footer link using the November 14 candidate as amended on November 20. G15-C1 adds conditional pre-payment links in both Checkout flows. G15-C2 adds a conditional policy link and direct refund form access in the FAQ. The production publication date is set to 2026-12-01. | Production policy text, date and links verified on 2026-12-21 |
| R42 | Partial | Founder full-Sale refund confirmation supports Lava.top refunds and operator-verified alternative transfers. Both paths use Sale-bound CSRF and preserve the same Sale and entitlement reconciliation. R42a–c implement authoritative `Sale.paid_at` and the [voluntary refund window assessment](architecture/commerce_and_delivery.md#voluntary-smartbudget-refund-eligibility-clock) on Admin Sale Detail. | [Sale #4 original-provider refund verified](#consultation-disposition-checkpoint---2026-12-05). Product-only and applicable exceptional or historical validation remain open under the pre-sale gate. Bundle item accounting is deferred under the first-release amendment |
| R43 | Partial | G15-A implements the bilingual Seller Information page and neutral footer link. G15-B links to the seller page from policy §9. G15-C1 links to it from both Checkout flows when the seller details are complete. The owner configured the production seller details. | Production seller information and pre-payment links verified on 2026-12-21 |
| R44 | Partial | Support and founder refund operations exist. G15-C4 synchronizes the policy and FAQ with the owner-approved 3/5/10-business-day response, review and bank-settlement distinctions. | G15 publication verified on 2026-12-21; separate support-capacity validation remains |
| R45 | Validated | The owner completed [Gate 3 pre-deployment acceptance](release_readiness.md#gate-3--smartbudgetsite-uiux-implementation-and-repeat-review) on 2026-11-23. | Production integration and end-to-end validation remain separate release requirements. |
| R46 | Implemented | Active R01–R55 source, documentation map and versioned supporting advisory are preserved by the documentation freeze. | None |
| R47 | Implemented | Owner confirms desktop Microsoft 365 Excel 2608 Click-to-Run Current Channel on Windows; final manual ActiveX setting/restart/recheck flow and corporate-policy boundary are reflected in RU/EN FAQ. | External product evidence is owner-verified, not independently reproduced by Codex; both bitnesses not claimed validated |
| R48 | Validated | Rebuilt RU/EN review releases 3 and 4 are active at version 1.0. Local ZIP, DB, R2 HEAD and downloaded-byte size/SHA-256 checks passed in review. The owner confirmed targeted cleanup of both old objects. Both production v1.0 archives matched their recorded sizes and SHA-256 hashes. | Verify the contents of archives downloaded through production customer delivery against the approved final commercial release |
| R49 | Partial | G10 product Checkout displays composition-sensitive delivery information. G15-C1 adds approved refund summaries and links to the policy when it is available. The no-universal-waiver boundary remains in force. | Production disclosures and policy links verified for both flows and locales on 2026-12-21 |
| R50 | Deferred until a concrete legal requirement is established | On 2026-11-20 the owner deferred the R50 Checkout checkbox, server-side validation, new Sale fields, migrations and purchase-email changes. | R50 remains deferred for the approved initial MVP scope. Reconsider only if a concrete new requirement or material change to the approved launch scope establishes that it is needed |
| R51 | Partial | The first public release offers separate SmartBudget product and standalone consultation purchases. New public bundle checkout is disabled. Existing bundle implementation and historical test data are retained for compatibility. Current refunds remain full-Sale. | R42 release-environment validation, applicable early-start consent and G15 composition-specific wording |
| R52 | Partial | G15-B renders the approved RU/EN Appendix B candidate with the Section 7 amendment. | G15 policy publication verified on 2026-12-21 |
| R53 | Implemented | R53-1 through R53-4B cover bilingual intake, durable notifications and receipt retry, protected Admin response and closure, and UTC weekday reminders. The three refund jobs completed scheduled production runs. [Job evidence](operations.md#production-operational-job-evidence) | [Request #1 operator workflow verified](#consultation-disposition-checkpoint---2026-12-05). Broader intake, notification, receipt recovery, reminder, provider outcome, and heartbeat validation remains open. Refund execution remains operator-controlled. |
| R54 | Partial | Full refunds revoke future protected access. Downloaded local copies remain under customer control. G15-B renders the approved stop-use/delete wording, subject to law and licence. | Published wording verified on 2026-12-21; explicit workbook EULA wording deferred until the next planned release. R55 excludes DRM |
| R55 | Deferred | Preventive activation/DRM/server-contact controls are explicitly outside first release; no corresponding site mechanism was found. | No first-release group or technical-debt obligation |

Independent R53-2 local verification reported 40 passing refund intake,
notification and PostgreSQL tests, 25 passing model registration and schema
parity tests, and 49 passing G13D recovery and dispatcher regressions. Ruff
passed for relevant changed Python files, and diff checks passed.

### UX-REFUND-01 Refund Request form polish

Implemented locally on 2026-11-22 against `d20172b` under Functional Freeze.
The form uses a dedicated stylesheet and a responsive card with left-aligned
fields, help text and submission feedback. Full-width controls and the blue
submit button have visible keyboard focus. The [approved RU/EN PAY- hint](release_uiux_requirements.md#refund-request-form-presentation-amendment--2026-11-22)
appears immediately below the required reference and is linked through
`aria-describedby`. The FAQ entry point, form protections, request processing
and shared download styles remain as before.

- Focused refund intake, Admin lifecycle, download, refund policy and FAQ pytest
  regressions passed (**92 cases**, `ux-refund-01-web`).
- Local Chromium passed (**12 cases**, `ux-refund-01-after`). Six refund form
  cases checked RU/EN at 320, 390 and 1280 px, with native required-field and
  email validation, the accessible hint, keyboard focus, hover, server
  rejection, success and absence of horizontal overflow. Each successful test
  submission recorded exactly one request without creating a refund operation.
  Six download cases passed. Baseline form screenshots are in
  `ux-refund-01-before`. The after run captured the initial, error and success
  states.

R45 acceptance is complete. R53 deployment and live operational validation
remain open.

### Admin Review and public review entry

Implemented locally on 2026-11-23 against `b12185c` under Functional Freeze.
The [owner-approved amendments](release_uiux_requirements.md#admin-review-and-public-review-entry-amendments--2026-11-23)
cover the compact English Sales capacity panel, the Refund Requests dashboard
link in empty and populated lists, and the localized public review link.
The review entry retains its topic across language switches. It uses the
existing qualifying-purchase lookup, submission validation and Admin
publication workflow. Download support references are resolved only for the
purchase/download topic.

- **164 focused pytest cases passed** for Admin offers and capacity,
  refund intake and Admin lifecycle, public navigation, Feedback prefill,
  reviews, download routes and Feedback API (`ux-admin-review-web`).
- **31 Chromium cases passed** across the regression run and focused
  review-entry rerun. At 1280 and 390 px, the capacity panel showed available,
  manually suspended and limit-reached states, and the protected controls
  suspended and resumed sales. With the capacity state missing, the panel
  reported sales closed and offered no control. In RU/EN, the footer opened
  the preselected review form, the topic survived language switching, an
  unqualified email kept submission disabled, and a qualifying purchase
  produced a stored, unpublished review. Capacity and review screenshots are
  in `ux-admin-review-browser` and `ux-admin-review-entry`.
- Two existing 375 px Reviews return-link border-color assertions failed in
  RU/EN and reproduced on clean `b12185c` (`ux-admin-review-baseline`).

Follow-up Gate 3 / R45 regression (2026-11-23): the complete Chromium
browser suite passed all 73 cases after correcting outdated test
expectations for the approved About portrait dimensions and the
mobile Reviews return-link border. That follow-up adjusted test expectations.
The owner completed Gate 3 and R45 acceptance on 2026-11-23. Production
capacity, refund operations, and other release-environment checks remain open.

### G1 implementation and validation

Implemented on 2026-11-04 against `df8ab87`. `app/web/navigation.py` supplies shared
navigation state and server-generated query-relative language links to normal
and rate-limit templates. Links preserve repeated/blank non-language query
values without repeating capability paths or trusting Host for link destinations.
Feedback switch links retain only already-resolved support references; rejected
references remain absent. This is navigation compatibility, not a Feedback feature.

`base.html` renders a non-link current language, keyboard-reachable alternate
language and `aria-current` primary section. Shared CSS adds underline/current
and focus states; its URL is versioned for cached-asset compatibility. About is
active on `/`; Products on product/detail/Buy/Checkout pages; unrelated public
pages have neither section active. The booking success route now uses `render()`
without changing consultation validation or lifecycle. Existing query/cookie/
default locale precedence and cookie lifetime/security settings are unchanged.

Validation through `.venv/Scripts/python.exe -m pytest`, each with external
`--basetemp` under `C:\Users\Admin\AppData\Local\SmartBudgetSite\pytest-temp`
and external `cache_dir` under the same project's `pytest-cache` directory:

- Focused public navigation, document language, booking and Feedback-prefill
  regression files: **57 passed** (`g1-language-navigation`).
- `tests/web`, `tests/test_rate_limiting.py` and
  `tests/test_capability_protection.py`: **215 passed** (`g1-language-navigation-web`).
- `browser_tests/test_checkout_polish.py -m browser`: **4 passed** at 1280/375 px
  in RU/EN (`g1-language-navigation-browser`). Keyboard switching, current-segment
  inertness, exact order composition, no email storage/URL transport, ordinary
  reload and no horizontal overflow were checked; generated desktop/mobile
  screenshots were visually inspected. Two dependency deprecation warnings remain.
- Changed-Python-file Ruff passes. Black checks pass for the other five changed
  Python files; `i18n.py` has the same pre-existing Black failure at HEAD and was
  not reformatted beyond adding G1 accessibility labels. `git diff --check` passes.

The first sandboxed pytest attempt could not create the required external temp
directory; the successful runs used authorized access to those locations. The
initial broader run exposed rejected support references in switch links; this
was corrected before the passing run above. The full suite, live providers,
real customer journeys and assistive-technology review were not run. G1 does not
close the overall UI/UX gate or implement any R04+ functionality.

### G2A / G7 / G8 Landing implementation and validation

Implemented against `7034dcb`. The scoped Landing now presents Hero → three levels
of financial resilience → future-expense consequences → PLAN/ACTUAL → balance
reconciliation. Sections 5.1.1–5.1.5 copy/captions are retained verbatim in both
locales; only new image alt/link labels and before/after labels were authored.
The Hero CTA targets `#sb-capabilities`. The old Telegram consultation block is
absent. Existing FAQ/review links and the temporary Buy tail remain; no footer
contact change, price, compatibility/practical block, new commercial offer,
consultation destination/marketing or checkout behavior was introduced.

Maintenance: `app/templates/sm_landing.html` uses the local `screenshot` macro for
figure/link/accessibility presentation. Section copy stays in `app/core/i18n.py`
under the Hero/reserves/future/transition/reconciliation keys; image stems map to
`app/static/img/smartbudget/landing/<lang>/g8_*_<lang>.png`. The supplied ten PNGs
are used unchanged (SHA-256 checked before/after); legacy images are retained.
Replace imagery/copy through these explicit section inputs, not a CMS or new
backend model. Landing-only CSS is versioned as `sm_landing.css?v=3`.

Key image crops pan inside keyboard-focusable regions on narrow screens rather
than shrinking spreadsheet text; original-image anchors open the exact PNG in a
new tab. Reconciliation is labelled before/after and stacks on mobile.

Validation through the configured `.venv` interpreter with required external
pytest temp/cache paths:

- Landing, existing reviews and public navigation web regressions: **57 passed**
  (`landing-g2a-g7-g8`). Approved copy, locale asset paths, image bytes/original
  links, reconciliation pair, removed block and working temporary Buy tail checked.
- Landing plus existing checkout/navigation Chromium cases: **8 passed** at
  1280/375 px in RU/EN (`landing-g2a-g7-g8-browser`). After improving the mobile
  original-link label, the **4 Landing cases passed again**
  (`landing-g2a-g7-g8-browser-final`). Keyboard panning, on-page CTA, opening an
  original, image loading, ordinary reload and no document horizontal overflow
  checked. Generated desktop/mobile screenshots were visually inspected.
- Focused Ruff and test-file Black checks and `git diff --check` pass. The existing
  `i18n.py` whole-file Black baseline remains outside this bounded change.

No full suite, live-provider/customer journey, screen-reader audit or independent
verification of workbook financial calculations was performed. The owner
supplied the final assets. G7/G8 validation is scoped to the first five blocks.

### UX-LAND-01 mobile Landing polish

The [mobile amendment](release_uiux_requirements.md#landing-mobile-presentation-amendment--2026-11-22)
centers the mobile H1 and section H2s at 23 and 21 px respectively. The Hero
uses a shorter underlined anchor link with a separate down arrow and a 44 px
touch target. A non-breaking space keeps the Russian practical-heading dash
with the preceding word. A 32 px mobile gap separates the commercial heading
from the product title, and the final Buy CTA fills the offer width.

The savings chart fits across the page and shows the overall trend. Its
small axis and legend labels require the linked original for detail. The
desktop reconciliation pair matches the centered text column, with two equal
figures and a 24 px gap. Both previews fit the mobile content width as a
vertical stack. The future-expense PLAN
and PLAN/ACTUAL crops use 580 and 520 px preview widths on phones to show
the first numeric column at 375 and 390 px. At 320 px, the wide crops still
need local panning to reach the values. All five figures link to their
original assets for fine labels and cell values.

Local validation on the `9394bfc` baseline passed 85 focused web tests and
eight Chromium cases in RU/EN at 320, 375, 390 and 1280 px. The browser cases
verified heading alignment, the Russian dash wrapping, keyboard focus and the
Hero anchor, image proportions and overflow, local panning, original-image
access, the offer heading gap and the full-width mobile Buy link. Visual
checks at 320, 375 and 390 px covered heading wrapping, image visibility and
offer spacing. No document overflow was detected. The reconciliation follow-up
passed 23 Landing web tests and all eight Chromium cases. RU/EN captures at
1280 and 390 px confirmed text-column alignment, corresponding captions and
readable proportional images without internal horizontal scrolling. Both
390 px screenshots matched the prior renders exactly. Ruff, Black on the
edited test blocks and `git diff --check` passed.

### G5 About / Products implementation and validation

Implemented against `9aec0b7`. About uses the complete approved 5.2 RU/EN copy
without shortening, semantic headings and left-aligned readable paragraphs. The
existing `/static/img/me.jpg` was capped at 320 px in G5. The later portrait
refinement sets its width to 350 px on desktop and retains the 320 px mobile
maximum. Old biography/bullets/cards are no longer rendered. ACCA qualification
versus former FCCA status and the two-year GeekBrains Full-Stack Developer
training wording are preserved exactly.

Products retains its catalog-driven presentation, with explicit description,
capabilities-heading and conditions translation keys. The approved 5.3 copy,
exactly three capabilities and localized details CTA link to the existing
Landing. The conditions line explicitly names Microsoft Excel for Windows,
local data storage and one-time purchase without subscription. A single modest
bordered card replaces nested gradient/shadow framing; no price or purchase CTA.

Validation: **37 passed** through `.venv` with external pytest temp/cache paths
(`g5-about-products`): 5 About/Products web/catalog checks, 28 existing public
navigation checks and 4 Chromium cases covering both pages in RU/EN at 1280/375 px.
All eight page screenshots were visually inspected. Browser checks cover photo
size, left alignment/paragraph widths, no document overflow, simplified card
styling and keyboard CTA navigation with locale continuity. Focused Ruff and
Black checks (catalog/new tests) and `git diff --check` pass.

R17/R19 are implemented. At the G5 baseline, R18 card/content was implemented
while its final requirements link remained pending. G6 now completes that link
to the actual compatibility section (see G6 below). G5 itself did not add FAQ,
G3/G4, G9, checkout, consultation, footer/contact or backend behavior work.
The focused G5 run excluded the full suite, live-customer checks, and
screen-reader validation. Requirement definitions were not modified. No commit
or push was made in that slice.

### UX-PROD-01 Products purchase CTA

The [2026-11-22 R18 amendment](release_uiux_requirements.md#r18-products-purchase-cta-owner-amendment--2026-11-22)
adds the localized primary Buy CTA as UI/UX Polish under Functional Freeze.
The link uses the existing purchase-selection route and the Landing Buy copy.
The card retains the approved content, secondary details link and system
requirements link. Products stays price-free. The Buy page continues to resolve
availability from the configured catalog.

Local validation on the `3f4dea9` baseline passed 109 focused pytest cases
covering Products, public navigation, document language, FAQ, Landing and
Checkout. Four Chromium cases covered RU/EN at 1280 and 390 px with an isolated
catalog. They verified visible keyboard focus, Enter navigation, locale
continuity, product-only Buy options and no horizontal overflow. All four
Products screenshots were visually inspected. Four existing Chromium FAQ cases
also passed, including navigation from the Products requirements link. Focused
Ruff, Black and `git diff --check` passed.

### G6 Compatibility / FAQ foundation implementation and validation

Implemented against clean `main` at `55cc6f2`. `app/faq_content.py` contains only
presentation data with explicit translation keys and paragraph/link blocks;
`faq.html` loops ordinary semantic group headings and native details/summary
questions. There is no CMS, persistence or accordion JavaScript. G6 implemented
About SmartBudget (4 questions) and Before You Buy (7 questions). Subsequent
groups use the same structure. The approved 5.6.1/5.6.2 copy remains intact.

The owner update supersedes the older R47 restriction against final public copy
and the older restart-free behavior. Narrow factual additions disclose the
confirmed manual Office-security boundary, localized Trust Center path, safer
prompt setting with Safe Mode enabled, required Excel restart and next-launch
recheck, plus the supported Microsoft 365 and 32/64-bit product matrix. Exact
validation configuration and reproduction limits remain internal. No unsafe
setting, automatic security change or experimental SendKeys recommendation is
published. Official Microsoft link targets are exactly those supplied in 5.6.2,
with new-tab/noopener behavior; RU retains official English targets.

Products adds a catalog-driven localized requirements link beside its conditions
to `/faq#system-requirements`, with sticky-header scroll clearance. G5 layout,
price-free content and product-details CTA are retained. R18/R31/R47 are
Implemented. The subsequent [R30 work](#r30-consultations-faq) completes the
Consultations FAQ group. G10 completes the
remaining Buy and Checkout disclosures under R32. The owner-verified Microsoft 365
environment is Excel 2608 Click-to-Run Current Channel on Windows, not an
independent Codex product test. 32-bit Excel was not separately practically
reproduced. These details stay internal: the public FAQ states support for both
32-bit and 64-bit Excel as a product compatibility commitment, not a claim that
every supported combination was reproduced during G6. The public future-release
boundary is retained; R47 is not reopened.

Validation through `.venv`, with required external temp/cache paths:
**57 passed** (`g6-faq-final`): 49 web checks (6 G6, 5 G5, 28 public navigation,
10 document-language) and 8 browser cases (4 G6, 4 existing G5), RU/EN at
1280/375 px. Native keyboard toggle/focus, Microsoft link reachability, long
answers, no nested scrolling/document overflow, locale continuity, actual Products
anchor positioning and card stability were checked. FAQ collapsed/expanded,
ActiveX guidance and Products screenshots were captured and visually reviewed.
Focused Ruff passes. Black passes for the FAQ data, catalog, route and changed
tests; the whole-file `i18n.py` check fails at baseline too, so unrelated
formatting is preserved. `git diff --check` passes. Initial new-test assertion and
changing-selector issues were corrected before the passing final run.

No full suite, screen-reader audit, live Microsoft-link availability test or
independent workbook/VBA test was performed. G6 validation did not cover
final R45 review or R48 artifact replacement. No G9/G10/G12/G14/G15
implementation, workbook/VBA,
Working Queue, deployment, commit or push work was performed. Requirement
definitions remain unchanged.

### G3 Feedback polish and validation

Implemented against `bce2a5e`. Fresh visits and successful submissions use the
required empty topic. Download-support visits retain intentional preselection
and prefill. The customers-only review label keeps the existing purchase
verification, and General question remains available before purchase with
optional email. The full-width submit, contained native picker, and approved
post-submit guidance retain the existing response ID and status announcements.

Focused validation passed **79 cases**: 11 Feedback prefill/render, 24 Feedback
API, 27 rate-limit, and 17 Feedback Chromium cases. The browser cases covered
RU/EN at 1280 px and 375 px, with eight form and confirmation screenshots
inspected. They exercised native keyboard and pointer file selection, purchase
verification, support prefill and reset, and file retention on 429 and 500
responses. Browser API responses were stubbed for those flows. The existing
Reviews case in the browser module was deselected.

In a separate manual check after implementation, the owner submitted a real
`general_question` with an empty email against local PostgreSQL. The response
returned a real message ID and the form reset to the neutral topic. The owner
accepted the desktop and 375 px mobile layouts, with no horizontal overflow
observed at 375 px.

The owner traced the initial HTTP 500 to PostgreSQL and Docker being stopped.
After starting the database, the same local submission succeeded.

### G4 Reviews visibility and validation

Implemented against `9cbed53`. Landing and the `/reviews` redirect resolve the
same exact RU/EN SmartBudget SKU. Landing uses one database existence query
with the public list's publication and feedback-type filters. The first
eligible review reveals the link on the next page load. The direct Reviews
page shows one approved empty-state message and a link back to SmartBudget.
Published reviews retain their existing public field projection and layout.

Focused validation passed **77 cases**: 18 Reviews, 14 Landing, 28 public
navigation, and 1 repository test, plus 16 Chromium cases across Reviews,
Landing, About/Products and checkout navigation. The four Reviews Chromium
cases used isolated SQLite fixtures and covered RU/EN at 1280 px and 375 px.
Empty and populated Reviews screenshots and representative empty Landing
screenshots were inspected.

### G10 Product Buy / Checkout implementation and validation

Buy presents the two language editions equally, describes the optional setup
session and shows catalog-owned prices. Checkout displays the selected product
and language, emphasizes Total and shows protected-download delivery with
booking instructions for bundles. Both screens include the approved compact
compatibility disclosure. When a requested add-on is unavailable, Checkout
withholds payment and offers an explicit product-only continuation for the
same SKU and currency.

Local validation used isolated catalog data and covered SKU/currency/add-on
preservation across RU/EN switches, unavailable selections and server-owned
totals. Chromium Buy and Checkout renders were inspected at 1280 px and 375 px.
See the [production journey evidence](#first-live-customer-journey-checkpoint---2026-12-04)
for the hosted payment and email outcomes.

### UX-BUY-01 Buy compatibility presentation

The [2026-11-22 R32 amendment](release_uiux_requirements.md#r32-buy-compatibility-presentation-owner-amendment--2026-11-22)
removed the final FAQ link from the Buy compatibility disclosure and kept both
localized paragraphs. Checkout retained the link at this stage.

Local validation on the `66fa949` baseline passed 97 focused web pytest cases and
six Chromium cases. The tests verified both localized disclosure paragraphs,
the link's absence on Buy and its presence on product-only and bundle Checkout,
plus FAQ and public navigation regressions. RU and EN Buy screenshots at 1280
and 375 px were inspected, with readable text and no horizontal overflow.
Chromium also exercised the default-off bundle path. Ruff and
`git diff --check` passed.

### UX-BUY-02 compatibility disclosure readability

The [2026-11-22 R32 amendment](release_uiux_requirements.md#r32-compatibility-disclosure-readability-amendment--2026-11-22)
splits the existing RU/EN Buy and Checkout copy into four paragraphs. The
unsupported Mac and web platforms sentence uses `<strong>`. Buy adds paragraph
spacing and a 1.65 line height. Checkout uses its existing paragraph styling.
This change kept the UX-BUY-01 link behavior in effect at the time.

Local validation on the `7ac05d9` baseline passed 97 focused web tests and six
Chromium cases. A direct comparison confirmed the four sentences match the
prior wording exactly in both languages. The tests verified paragraph order,
semantic emphasis, FAQ link behavior and absence of horizontal overflow.
Buy and product-only Checkout screenshots were inspected in RU and EN at
1280 and 390 px. Focused Ruff, Black on the edited test blocks and
`git diff --check` passed.

### UX-CHECK-01 Checkout compatibility link removal

The [2026-11-22 R32 amendment](release_uiux_requirements.md#r32-checkout-compatibility-link-removal-amendment--2026-11-22)
removes the compatibility FAQ link from Checkout and deletes the shared
template's link toggle. Buy and product Checkout continue to display the four
RU/EN paragraphs and the emphasized Mac and web restriction. Products retains
its link to the standalone FAQ. Checkout retains the refund policy and seller
information links.

Local validation on the `c6cf03c` baseline passed 102 focused web tests and 10
Chromium cases. Buy and product Checkout showed all four paragraphs with
semantic emphasis and without the compatibility FAQ link in both languages.
Screenshot inspection and browser checks at 1280 and 390 px showed readable
disclosures with no horizontal overflow. Products-to-FAQ navigation and
Checkout legal link regressions passed. Ruff, Black on the edited test blocks
and `git diff --check` passed.

### G11 standalone payment boundary implementation and validation

The separate service/provider mapping and operator CLI configure Lava.top
routing for an exact standalone consultation. Initiation resolves catalog
currency and amount, snapshots one service SaleItem and persists the provider
invoice identity on a pending Sale without a Product. Paid reconciliation uses
the existing item-owned entitlement workflow.

Local regression coverage uses stubbed Lava.top calls and verifies exact RUB/EUR
resolution, no discounted add-on fallback, recoverable invoice failure,
reconciliation-required commit failure and idempotent consultation-only
fulfillment. Migration `4b1e9d62c730` was upgraded, downgraded and re-upgraded
on isolated PostgreSQL 16, and `alembic check` reported no schema drift.
G12 now connects this boundary to public Checkout. The
[production journey checkpoint](#first-live-customer-journey-checkpoint---2026-12-04)
records a confirmed standalone payment.

### G12 public Consultations and standalone Checkout

The public catalog selects the active offer for the current language's package
and displays its catalog currency. A matching add-on price is informational.
When the standalone offer is missing, ambiguous or unmapped, the catalog
withholds its purchase link. Checkout preserves the exact service and currency
on language switches and shares the product Checkout per-IP POST rate limit.

Local tests use isolated catalog data and stubbed Lava.top invoices. They cover
RU/EN catalog and Checkout, service-only Sale snapshots, rejected selections,
provider and reconciliation failures, and unchanged product and bundle checkout
behavior. Chromium covers RU/EN navigation and both purchase pages at 1280 px
and 375 px. See the [production purchase](#first-live-customer-journey-checkpoint---2026-12-04)
and [booking evidence](#production-consultation-booking-and-rescheduling).
Guest access, screen sharing, and meeting-platform fallback checks remain open.

### UX-CONS-01 public Consultations presentation

The [2026-11-22 amendment](release_uiux_requirements.md#consultations-booking-copy-and-unavailable-notice-amendment--2026-11-22)
updates the RU/EN booking paragraph to explain the email and secure link after
payment confirmation. The standalone Checkout delivery hint uses the same
translation. The existing unavailable message appears in a light-gray notice
when the page withholds the purchase action.

Local validation on the `5648201` baseline passed 73 focused web tests and four
Chromium cases. Tests verified exact RU/EN booking copy, standalone Checkout
navigation, and the existing availability behavior. The Chromium cases
exercised both purchase states at 1280 and 390 px using isolated catalog data
and manual sales suspension. All eight Consultations screenshots were inspected
and showed readable text with no horizontal overflow. The notice text contrast
was 7.07:1, above the WCAG AA minimum for normal text. Ruff, Black on the edited
test blocks and `git diff --check` passed.

### UX-CONS-02 mobile Consultations layout

The [2026-11-22 amendment](release_uiux_requirements.md#consultations-mobile-layout-amendment--2026-11-22)
centers the 23 px heading at the site's mobile breakpoint. The introduction
uses the same left-aligned typography, width and spacing as the body
paragraphs. The page uses smaller mobile side insets and tighter offer and
booking headings. The UX-CONS-01 unavailable notice uses centered text on
mobile, with the original background, border, padding and contrast.
R39 production validation remains open.

Local validation on the `be61bdd` baseline passed 73 focused web tests and six
Chromium cases. Browser checks covered shared introduction and body typography,
mobile-only notice alignment, offer layout and both purchase states in RU/EN
at 320, 390 and 1280 px. Chromium measured two heading lines in both languages
at 390 px. Mobile screenshot inspection confirmed natural wrapping at 320 px,
where the Russian heading uses three lines. Both states fit without horizontal
overflow. The four 1280 px Consultations screenshots matched the prior desktop
renders exactly. Ruff, Black on the edited test block and `git diff --check`
passed.

### R30 Consultations FAQ

The [owner-approved amendment](release_uiux_requirements.md#r30-consultations-faq-owner-amendment--2026-11-22)
adds eight RU/EN questions between Purchase and Delivery and Support and
Refunds through the existing native accordion. The price answer links to
Consultations for the current standalone offer. The booking and rescheduling
answers use the existing feedback form and support address.

Internally, payment confirmation records `Sale.paid_at` and creates the
consultation entitlement in the same reconciliation transaction. The booking
deadline uses the entitlement creation time plus 14 days. The approved FAQ
uses payment confirmation as the customer-facing reference and clarifies
that the period applies to initial booking. See the
[remaining R39 validation](release_readiness.md#refund--cancellation-policy-and-consent--mandatory-pre-sale-gate).

Local validation on the `c0e2545` baseline passed 103 focused web and service
tests and six Chromium cases. The tests verified all five groups in order,
the exact RU/EN Consultations questions and paragraphs, the price and support
links, keyboard and pointer accordion use, visible focus, and language
switching. The four pre-existing FAQ groups and their translations were
compared with the baseline. Chromium checks in RU/EN at 1280, 375 and 390 px
found no horizontal overflow. The 1280 and 390 px renders were visually
inspected. Ruff, Black on the edited test blocks and `git diff --check` passed.

### Decision dependencies

The owner has completed D1–D6 at the product and architecture level.
Implementation, publication and external validation remain separately tracked.

| Decision | Owner-approved outcome | Remaining work |
| --- | --- | --- |
| D1 — Landing prices | **Decision complete.** Price-free Hero. The concluding section may show the current database-owned price and link to Buy. The approved 2,990 RUB / 35 EUR launch values are recorded in [commerce architecture](architecture/commerce_and_delivery.md#smartbudget-10-launch-pricing-and-product-use-rights). | G9 offer locally validated. Release-environment catalog validation remains open |
| D2 — Public contact boundary | **Decision complete.** Feedback and `support@neocitrix.com` where applicable are the official support path. Personal Telegram, WhatsApp, Facebook, VK, LinkedIn and email are excluded as public contact channels. Paid consultation remains separate. | G2B locally validated; UX-001 public validation passed on 2026-12-20 |
| D3 — Standalone consultation checkout | **Architecture decision complete.** Standalone `ServiceAddon` and separate service provider mapping under [commerce architecture](architecture/commerce_and_delivery.md#standalone-service-routing-d3). | G11 and G12 implemented locally. Real provider validation remains open |
| D4 — Refund, withdrawal and seller information | **Product and architecture decision complete.** [Approved refund rules](architecture/commerce_and_delivery.md#approved-refund-rules-and-customer-requests-d4) and [consent and seller boundary](architecture/commerce_and_delivery.md#public-refund-policy-and-supply-consent-boundary) define the target. | G15 publication verified on 2026-12-21; R42/R53 operational follow-up remains. R50 implementation is deferred until a concrete legal requirement is established |
| D5 — Purchase-email language | **Implemented locally.** Both public Checkout flows persist the order language on Sale at creation. Rendering and retries use the stored language. | Release-environment delivery validation remains open |
| D6 — Updates and support | **Decision complete.** Indefinite use of the purchased release, separately purchased new releases, possible corrected file as a defect remedy, and separate ordinary support and paid consultation. See [commerce terms](architecture/commerce_and_delivery.md#release-updates-and-support-d6). | Website terms verified on 2026-12-21; explicit EULA wording deferred until next planned release; separate G14 delivery checks remain |

The current refund implementation remains founder-operated and full-Sale only.
It cannot yet preserve unaffected item access after an add-on-only refund.
Provider execution limits and pending machine-readable refund verification are
operational dependencies. The approved model does not establish independent
legal certification or authorize publication of the recovered policy.

### Accepted implementation groups

This is the accepted execution grouping for the mapped state, not a second
backlog or authorization to implement every group. Each sprint still needs a
separate bounded end state and verification commands. Shared R-IDs denote
surface-specific slices, not duplicate requirements.

| Group | R-IDs | Scope and dependencies |
| --- | --- | --- |
| G1 — Language/navigation | R01–R03 | **Accepted G1 scope implemented and validated**. G12 adds Consultations navigation. |
| G2A — Remove obsolete Telegram Landing block | R05 | **Implemented and validated**; complete heading/text/CTA removal, independently of D2; footer untouched. |
| G2B — Final public contact boundary | R04 | **Implemented and locally validated** in RU/EN on desktop and mobile. UX-001 public validation passed on 2026-12-20. |
| G3 — Feedback polish | R24–R27 | **Implemented and focused-validated.** See [G3 validation](#g3-feedback-polish-and-validation). |
| G4 — Reviews visibility | R28–R29 | **Implemented and focused-validated.** See [G4 validation](#g4-reviews-visibility-and-validation). |
| G5 — About / Products | R17–R19 | **Implemented and validated**; R17/R19 presentation retained, R18 final compatibility link completed by G6. |
| G6 — Compatibility / FAQ foundation | R30–R32, R47 | **Foundation implemented and validated**: grouped structure, R31, FAQ/Products R32 portion and R47. See [R30](#r30-consultations-faq) for completion of the FAQ groups. |
| G7 — Landing foundation | R07, R09, R11–R12 | **Accepted first-five-block scope implemented and validated**; approved Hero/reserves, shared image macro and supplied assets; G9 separate. |
| G8 — Landing demonstrations | R11, R13–R15 | **Implemented and validated** with exact supplied future-expense, PLAN/ACTUAL and reconciliation images/copy. |
| G9 — Practical/commercial Landing | R07, R08, R10, R16, Landing portions of R32/R34 | **Implemented and locally validated**: approved practical conditions, visible compatibility disclosure, database-priced concluding offer, Buy CTA and optional add-on note. |
| G10 — Product Buy / Checkout | R20–R23, applicable R32/R34/R49 | **Implemented and locally validated**: equal language cards, add-on terms, order summary, composition-sensitive delivery and compact compatibility disclosures. Policy publication remains with G15. |
| G11 — Standalone payment boundary | R06, R38 | **Implemented and locally validated**: separate provider mapping, operator configuration, service-only initiation and existing paid reconciliation. |
| G12 — Public Consultations | R03, R06, R23, R34, R38, applicable R51 | **Public catalog, navigation and standalone Checkout implemented and locally validated**. See [production evidence and remaining checks](#g12-public-consultations-and-standalone-checkout). |
| G13 — Purchase email | R35, R40 | **Implemented and locally validated.** Stores `Sale.purchase_language`, uses `en` for historical orders, renders the approved HTML/plain-text emails and blocks expired download links. Migration checks unresolved sends before switching templates. Release-environment delivery validation remains open. |
| G13B — Customer Email Correction | REL-001 | Implemented locally in Admin Sale Detail for paid product-only Sales after independent payment verification. Consultation-only and mixed Sales use manual support. [Production validation remains open](release_readiness.md#g13b--customer-email-correction). |
| G13C — Reissue Download Access | REL-001 | Implemented locally. Recovery rotates the existing token for 24 hours, snapshots previous attempts and provides a separate operator-triggered Resend send. [Production validation remains open](release_readiness.md#g13c--reissue-download-access). |
| G13D — Purchase Delivery Monitoring | REL-001 | G13D-1 local detection and PostgreSQL incident history are complete. G13D-2a [Lava.top recovery](operations.md#g13d-2a-lavatop-payment-recovery), G13D-2b [Resend webhook monitoring](architecture/commerce_and_delivery.md#g13d-2b-resend-webhook-delivery-monitoring), and G13D-2c [safe automatic purchase-email recovery](operations.md#g13d-2c-purchase-email-recovery) are implemented and locally validated. G13D-3a implements the PostgreSQL notification outbox and materializer. G13D-3b implements the [one-pass Alert Dispatcher](operations.md#g13d-3-operational-monitoring-target) with Telegram-first delivery and SMTP fallback. G13D-3c units are installed in production. Scheduled Purchase Email Recovery, live processing and Better Stack monitoring remain open under the [release gate](release_readiness.md#g13d--purchase-delivery-monitoring). |
| G14 — Delivery presentation / FAQ | R33, R36–R37 | Implemented and locally validated with 55 focused pytest cases and 10 Chromium cases. Live delivery and interrupted and repeat download checks remain open. |
| G15 — Policy publication | R41, R43–R44, R49, R51–R52, R54 | G15-A and G15-B implement the seller and policy pages and footer links. G15-C1 implements pre-payment disclosures in both Checkout flows. G15-C2 implements the bilingual Support and Refunds FAQ. G15-C3 implements the bilingual purchase-email summaries for the separate purchase paths. Production seller information and the publication date are configured. Production publication acceptance passed on 2026-12-21. The [pre-sale gate](release_readiness.md#refund--cancellation-policy-and-consent--mandatory-pre-sale-gate) retains separate refund-operation validation. The owner-approved initial MVP legal and market-risk assessment is complete (2026-12-04). |

R42 original-provider and alternative full-Sale confirmations and R53 intake
through reminder dispatch are implemented locally. R39, R42 and R53 require
release-environment validation. G15 synchronized publication was verified on 2026-12-21. R45 and
R46 are complete, R48 is validated in review, and R55 remains deferred.

G1, G2A, G5 presentation/content and the accepted G7/G8 scope are implemented.
G6 foundation and the R18 requirements link are also implemented. G10 completes
R32, and R30 now includes all five FAQ groups. Further bounded tasks must
be explicitly scoped from the accepted groups; independent work need not wait
for unrelated decisions. G9 completes the seven-block Landing. G11 precedes
G12. Gate 2 is complete in review. Follow the
[owner-approved rollout](release_readiness.md#gate-4--production-deployment-and-live-integration-validation)
for remaining production work.

### Validation-only and operational dependencies

Keep these separate from implementation; their existence does not authorize
speculative code changes or provider operations:

- Owner-verified Microsoft 365 validation is recorded above for Excel 2608,
  Click-to-Run, Current Channel on Windows; it is not a pending R47 requirement.
  Both Excel bitnesses are not independently established by that evidence, and
  no future-release guarantee is inferred.
- Complete the [remaining Calendly integration checks](release_readiness.md#refund--cancellation-policy-and-consent--mandatory-pre-sale-gate)
  before deciding whether architecture must change.
- Actual meeting-platform/guest/screen-sharing and fallback validation before
  publishing conditional platform claims.
- Actual purchase-email receipt/content and capability-link validation after
  implementation, plus download expiry/interruption/repeat-download/support flow.
- Later live payment/provider validation under the deployment gates.
- Validate the implemented D4 refund workflows, provider outcomes, and customer
  communications in the release environment. Item-level refund accounting
  remains deferred.
- Owner confirmation of 3/5-business-day support readiness, distinct from the
  provider-reported bank settlement period.

Concrete validation findings may justify later bounded implementation tasks.
These are remaining release-environment checks. The current deployment stage
is recorded [above](#3-production-deployment-and-live-validation).

## Intentionally deferred

- strict one-time download completion and automatic completion detection
- richer download-attempt audit data and backend file proxying
- Administrative feedback deletion workflow: implement a protected admin-only
  workflow for permanently deleting Feedback messages together with their
  attachments. The implementation should preserve the approved attachment
  lifecycle, safely clean up filesystem objects, and remain independently
  reviewable after completion of the Official Release Backlog.
- consultation cancellation synchronization
- persisted webhook audit storage, delivery correlation, metrics, and replay
  diagnostics
- advanced admin authentication beyond the accepted MVP token/cookie approach
- advanced BI, cohort, attribution, retention, CRM, helpdesk, and enterprise
  administration features
