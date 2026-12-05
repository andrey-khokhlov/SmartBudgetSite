# Backend Architecture

## Purpose

This is the authoritative source for backend structure, layer boundaries, and
implementation patterns. Domain-specific rules are documented in:

- `commerce_and_delivery.md`
- `consultations.md`
- `feedback.md`

See `../current_state.md` for implementation status and priorities.

## High-level layers

### Web layer (`app/web`)

- Renders HTML pages with Jinja templates.
- Handles browser-based interactions.
- Returns `TemplateResponse` or `RedirectResponse`.

### API layer (`app/api/v1`)

- Provides JSON endpoints and webhooks.
- Serves frontend, provider, or external-client integrations.
- Returns structured Pydantic data or safe provider responses.

### Service layer (`app/services`)

- Contains business logic and lifecycle transitions.
- Remains independent from HTTP request/response and template rendering.
- Is reusable across Web and API entry points.
- May raise `HTTPException` under the existing project convention.
- Uses `flush()` rather than owning commits when participating in a larger
  transaction.

### Repository layer (`app/repositories`)

- Encapsulates database access and reusable queries.
- Performs lookup and persistence work, not lifecycle decisions.

### Core layer (`app/core`)

- Owns infrastructure including database setup, settings, logging, and i18n.

### Dependencies (`app/dependencies`)

- Provides shared dependency injection.
- `get_db` from this package is the single database-session dependency and must
  not be duplicated.

## Request flow

```text
Web/API route
    -> Service
        -> Repository
            -> Database
```

Routes remain thin. Provider integrations may add translation, verification, or
orchestration services between a route and a domain lifecycle service, but the
same responsibility boundaries apply.

## Transaction boundaries

Payment preparation and low-level entitlement services may:

- validate business rules;
- create or update records;
- flush the database session.

They must not commit. Higher-level orchestration owns transaction completion.
Payment preparation services also must not communicate directly with payment
providers; provider adapters/orchestration own that integration boundary.

Feedback submission is one complete application workflow. Its application
service owns the database transaction, while feedback repositories create and
flush message and attachment rows without committing. The service commits only
after every accepted local attachment file and database row has been persisted;
on any workflow or commit failure it rolls back the database session and removes
the files written by that submission.

Release upload is also a complete application workflow because it crosses the
database and R2 boundary. The product-release service owns validation, upload,
storage verification, database flush and commit, rollback, and compensation.
Repositories remain database-only and the admin route only translates service
outcomes into HTTP responses. An uploaded object is deleted only when a fresh
database ownership check proves that no `ProductRelease` owns its unique key;
uncertain ownership is retained for manual reconciliation.

Feedback attachments use private local storage below the configured
`UPLOAD_DIR/feedback` directory. Database rows retain only validated relative
`feedback/<random-name>.<extension>` keys. Physical paths are resolved by the
feedback attachment service and must remain below that dedicated root; routes
and repositories never accept or expose arbitrary filesystem paths.

## Design principles

- Keep routes thin and move conditional validation or multi-step updates into
  services.
- Keep repositories focused on data access.
- Keep services independent from template rendering.
- Do not mix HTML presentation rules with business rules.
- Reuse the single dependency-injection entry point.
- Keep external-provider payloads and signature formats out of domain services.
- Keep deterministic financial and business rules in application code, not GPT.

## Feature implementation pattern

1. Define business behavior in a service.
2. Use the service from the Web or API route.
3. Use repositories inside the service for reusable queries.
4. Add service tests for business logic and route tests for critical wiring.

Service tests validate business behavior, database changes, and errors. Route
tests validate HTTP wiring. When a route accumulates multiple conditions,
validation logic, or database updates, move that work into a service.

## Configuration boundary

Settings are defined in `app/core/config.py`. Provider signing secrets and other
credentials are server-owned configuration and must never come from request
headers or user input. Operational rules for `.env`, `.env.example`, deployment
configuration, and secret handling are in `../operations.md`.

## Abuse-sensitive request boundary

Rate limiting is application infrastructure in `app/core`. A narrowly scoped
ASGI middleware applies the approved IP and capability rules before request
body parsing, while route/dependency boundaries add normalized-email,
verified-webhook, and invalid-admin-authentication rules when those identities
become trustworthy. Services and repositories contain no rate-limit decisions.

An unauthenticated HTML navigation request to an Admin page redirects to
`/admin/login` before charging the login-attempt bucket. The login POST,
protected API requests, and protected state-changing requests retain their
existing authentication and rate limiting. The Caddy perimeter still applies.

The Admin Sale Detail consultation disposition POST also requires a signed
CSRF cookie and matching form token. The signature is specific to the
disposition action, Sale, and consultation entitlement. Validate it before
calling the cancellation service and reject the action when `SECRET_KEY` is
unavailable.

The limiter uses thread-safe process-local rolling windows, monotonic time,
bounded identity storage, expired-entry cleanup, and keyed HMAC identities.
Raw client addresses, emails, capability tokens, credentials, cookies, and
webhook signatures are not retained as limiter keys. Capacity exhaustion or an
unavailable limiter fails closed. Tests replace time with an injected clock and
never wait for real windows.

Initial production supports exactly one application worker and requires
application rate limiting. The Caddy perimeter uses an internal authorization
route and a separate bounded limiter. Production ASGI forwarding middleware
records Caddy's exact TCP peer before setting the validated client IP and
scheme. The internal route checks the recorded peer. Perimeter token buckets
and the shared rolling cap are debited together before Caddy forwards the
original request.
Application policies still run once on the original request. Process restart
resets both limiters. Multi-worker production is prohibited until a shared
atomic limiter backend is separately approved.

## Browser-facing static compatibility

Templates and their JavaScript and CSS assets form one browser-facing contract.
When a template change is incompatible with a previously cached asset, the
changed asset URL must receive an explicit version query parameter or a content
hash. A deployment must not rely on customers performing a hard refresh to make
the page functional.

Validation for such changes must include a normal browser refresh with
previously cached assets. Cache incompatibility that can prevent initialization,
hide required controls, or break interaction is a release risk even when the
server response and API behavior are correct.

## HTML document language

The selected UI locale and the primary language declared by an HTML document
are separate template context values. `lang` controls translations, while
`document_lang` supplies the root `<html lang>` attribute.

Localized public pages derive both values from the authoritative language
resolution in `app/core/i18n.py`. Administrative pages explicitly declare
English because their primary interface is currently English. Every site HTML
response must provide a non-empty supported language tag; the base template
does not hide missing context with a fallback.

## Database schema parity

`Base.metadata.create_all()` against SQLite does not prove that the production
PostgreSQL schema matches SQLAlchemy models or Alembic history. In particular,
SQLite-only test setup can mask missing server defaults and differences in
constraint or index behavior.

Migration-sensitive behavior must be validated by applying the Alembic chain to
PostgreSQL and inspecting the resulting schema. Validation must cover, as
applicable:

- server defaults and nullability;
- constraints and unique indexes;
- backfills and existing-row invariants;
- PostgreSQL-specific types, expressions, and partial-index behavior.

This is an ongoing validation requirement for schema changes, not a one-time
release check.
