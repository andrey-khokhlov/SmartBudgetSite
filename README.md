# SmartBudget

SmartBudget is a forecasting-first personal financial decision-support product that helps people understand likely financial outcomes before making decisions.

It combines forward-looking financial planning, deterministic calculations, business intelligence, automation, and application engineering in one evolving system.

## Purpose

Personal finance tools often focus on recording what has already happened. SmartBudget is designed around a different question:

> What is likely to happen next, and what does that mean for the decision I am considering now?

The product helps users evaluate affordability, financial sustainability, future cash-flow pressure, and the consequences of changing a plan as new financial information becomes available.

SmartBudget is not merely an expense tracker, an accounting system, or an opaque AI adviser. Its purpose is to provide a structured, inspectable basis for personal financial decisions while keeping the user in control of the plan.

## Current Status

SmartBudget has entered its first public release and is actively evolving.

The first public version (v1.0) is available through the bilingual SmartBudget website. The live application supports product presentation, purchases, controlled digital delivery, consultation booking, and customer-support workflows.

SmartBudgetSite is deployed and operating in a production environment. Its public application and supporting infrastructure have been implemented, tested, and validated through real user journeys, including purchases, product delivery, consultation booking, and refund processing.

The product continues to evolve. Public availability should not be confused with established product-market fit, sustained commercial traction, or completion of the longer-term product roadmap.

**Live application:** https://smartbudget.neocitrix.com/

## What the System Supports

This repository contains SmartBudgetSite: the public web application and operational platform responsible for presenting, distributing, and supporting the SmartBudget product.

### Product Presentation

- Bilingual English and Russian web interface.
- Public product catalogue and product-specific landing pages.
- FAQ and supporting product information.
- Structured product, edition, price, and availability management.
- Public consultation information and booking entry points.

### Purchase and Payment Workflows

- Hosted checkout through an external payment provider.
- Provider-independent payment preparation and reconciliation architecture.
- Payment confirmation and purchase verification workflows.
- Persistent sales and purchased-item records.
- Purchase-linked product and consultation entitlements.
- Full-refund administrative workflow with explicit confirmation of the provider-side operation.

### Product Delivery

- Product releases linked to eligible purchases.
- Controlled download entitlements with configurable expiration and attempt limits.
- Protected product access pages.
- Private Cloudflare R2 object storage.
- Signed delivery URLs rather than direct application-server file delivery.
- Purchase confirmation and product delivery emails.
- Administrative recovery workflows for delivery issues.

### Consultation Management

- Consultation products and purchase-linked entitlements.
- Calendly integration for appointment booking.
- Booking lifecycle persistence and reconciliation.
- Consultation cancellation handling and administrator notifications.
- Protected booking workflows.

### Feedback and Customer Support

- Structured feedback for website, product, purchase, and download issues.
- Optional supporting attachments with validation.
- Administrative review, resolution, and reply workflows.
- Purchase and download support references.
- Public product reviews where publication has been explicitly approved.

### Product Operations

- Administrative management of products, prices, releases, and sales.
- Product release upload and publication workflows.
- Sales and payment-status administration.
- Consultation entitlement management.
- Database migrations and automated tests supporting continued evolution.

### Operational Safeguards

- Protected administrative routes.
- Rate limiting for sensitive workflows.
- Validation and resource limits for uploaded files and product archives.
- Secure handling of purchase and download capabilities.
- Explicit handling of unavailable storage, invalid entitlements, expired access, and uncertain external operations.
- Operational monitoring, backup, and recovery procedures.

## Product and Engineering Principles

### Forecasting Before Recording

SmartBudget is designed primarily to support forward-looking decisions rather than merely document past transactions.

Historical financial information provides the starting point, but the main objective is understanding future consequences.

### Deterministic Calculations

Core financial results should be derived from explicit, reproducible rules.

The same inputs should produce the same outputs, and important calculations should remain inspectable and understandable.

### User Control

The system should help users understand consequences and alternatives without taking control of the financial plan away from them.

Financial decisions remain with the user.

### Maintainable Architecture

Business rules, data access, application services, and presentation concerns are kept separate so that the system can be tested, reviewed, and changed safely.

### Progressive Automation

Repetitive operational work should be automated where this improves reliability, but automation should not hide important decisions or weaken accountability.

### Responsible Use of AI

Future AI capabilities may support explanation, navigation, and interpretation.

They should not replace deterministic financial logic or present uncertain outputs as authoritative financial advice.

## Architecture

SmartBudgetSite is structured as a layered web application rather than a collection of independent endpoints.

### Presentation Layer

Server-rendered Jinja2 pages provide the public website, product catalogue, product landing pages, feedback flows, download pages, consultation booking pages, and administrative interfaces.

English and Russian content is resolved through the application localisation layer.

### Web and API Routing

Public web routes, administrative routes, and versioned API endpoints are kept separate.

Administrative routes require explicit authentication, while sensitive public workflows are protected by request validation, capability controls, and rate limiting.

### Application Services

Business workflows are implemented in dedicated services rather than directly inside route handlers.

These services coordinate:

- Product and release management.
- Purchase preparation and payment reconciliation.
- Purchase verification and entitlement creation.
- Product delivery and download recovery.
- Consultation entitlement and booking workflows.
- Feedback processing and customer support.
- Administrative notifications and operational recovery.

### Data Access and Persistence

SQLAlchemy models represent the application data, while repositories isolate database access from business logic.

Alembic migrations provide controlled schema evolution for PostgreSQL.

Transaction ownership and database constraints protect important business invariants and prevent unintended duplicate operations.

### Payment Integration

Payment processing is implemented through a provider-independent application boundary.

Lava.top provides the current hosted checkout integration. Provider invoice identities, payment confirmation, and reconciliation are handled through application-owned workflows.

The application remains responsible for validating payment ownership and creating the corresponding product or consultation entitlements.

### Product Delivery

Product releases are associated with eligible purchases and exposed through time-limited download entitlements.

Release archives are stored in private S3-compatible object storage using Cloudflare R2.

Files are delivered through signed URLs rather than directly from the application server.

### External Integrations

The application integrates with external services for specific operational responsibilities:

- **Lava.top** — hosted payment processing.
- **Calendly** — consultation scheduling and booking lifecycle events.
- **Resend** — transactional emails and administrator notifications.
- **Cloudflare R2** — private product-release storage and delivery.

These integrations are isolated behind application services and explicit configuration boundaries.

### Quality and Operational Controls

Automated tests cover application behaviour and evolving business workflows.

Validation, rate limiting, protected administrative access, explicit error handling, configuration checks, database migrations, backup procedures, and operational monitoring support safer operation in development and production environments.

## Technology

**Application:** Python, FastAPI, Uvicorn

**Data and persistence:** PostgreSQL, SQLAlchemy, Alembic

**Validation and configuration:** Pydantic, pydantic-settings

**Web interface:** Jinja2, HTML, CSS, Vanilla JavaScript

**Storage and delivery:** Cloudflare R2, S3-compatible APIs, boto3

**External integrations:** Lava.top, Calendly, Resend

**Testing:** pytest, pytest-asyncio, HTTPX

**Packaging and local development:** Docker, Docker Compose

## Scope and Limitations

This repository contains SmartBudgetSite: the public web application and operational infrastructure used to present, distribute, and support SmartBudget.

It does not contain the complete SmartBudget financial model or the distributable product files themselves.

The core personal financial planning product is maintained separately from the web application. SmartBudgetSite provides the infrastructure for its public presentation, commercial distribution, delivery, and customer support.

The application is already deployed and operating in production. However, this repository should not be treated as a universal production deployment template.

Some workflows depend on external services and valid credentials, including payment processing, mail delivery, Calendly integration, PostgreSQL, and S3-compatible object storage.

A basic local application instance can be started without exercising all external integrations, but the corresponding workflows will remain unavailable until they are configured.

Reproducing the production environment requires environment-specific configuration and appropriate security, deployment, backup, monitoring, and recovery procedures.

The product remains under active development. Its public availability does not imply that every planned capability has been implemented or that commercial demand has been established.

## Development Setup

### 1. Clone the Repository

```bash
git clone https://github.com/andrey-khokhlov/SmartBudgetSite.git
cd SmartBudgetSite
```

### 2. Create and Activate a Virtual Environment

```bash
python -m venv .venv
```

Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Environment

Copy the example configuration.

Windows:

```powershell
Copy-Item .env.example .env
```

Linux or macOS:

```bash
cp .env.example .env
```

Then replace the example values with local development credentials.

The application reads `.env` by default. A different configuration file can be selected through the `ENV_FILE` environment variable.

Configuration covers:

- Application environment, host, port, and CORS.
- PostgreSQL connection and credentials.
- Application secrets and administrative access.
- Mail delivery and administrator notifications.
- Payment provider integration.
- Calendly consultation integration.
- Cloudflare R2 product-release storage.
- Download token lifetime, signed URL lifetime, and attempt limits.
- Upload and rate-limiting safeguards.

Do not commit real credentials or production secrets.

### 5. Start PostgreSQL

Docker Compose currently provisions the local PostgreSQL service:

```bash
docker compose up -d
```

To stop it:

```bash
docker compose down
```

The Compose configuration does not start the FastAPI application itself.

### 6. Apply Database Migrations

```bash
alembic upgrade head
```

### 7. Run the Application

```bash
python run.py
```

The default example configuration exposes the application at:

```text
http://127.0.0.1:8800
```

### 8. Verify the Local Instance

```bash
curl http://127.0.0.1:8800/v1/health
```

Expected response:

```json
{"status": "ok"}
```

### 9. Run the Test Suite

```bash
pytest
```

## License

Copyright © Andrey Khokhlov.

No license is granted to use, copy, modify, distribute, or create derivative works from this source code unless explicit written permission is provided.
